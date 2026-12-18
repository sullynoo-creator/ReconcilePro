"""Kiểm thử giao diện bằng Streamlit AppTest và dữ liệu lõi thật."""
import csv
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from collections import Counter
from streamlit.testing.v1 import AppTest
import thuat_toan as tt

APP = Path(__file__).with_name("app.py")
EXPECTED = {
    100: (108, (66, 8, 11, 9, 3, 6, 2, 3), (217464000, 226972500, -9508500, 120000)),
    1000: (1008, (618, 94, 100, 71, 60, 60, 2, 3), (2359479000, 2348972000, 10507000, 840000)),
    10000: (10008, (6495, 824, 829, 684, 574, 597, 2, 3), (23918024000, 23931340500, -13316500, 6515000)),
}
PAGES = ["Tổng quan", "Kết quả đối soát", "Top-K sai lệch", "Tra cứu", "CTDL & Giải thuật", "Xuất báo cáo"]
STATUSES = ["MATCHED", "WITHIN_TOLERANCE", "DISCREPANCY", "REVIEW_REQUIRED",
            "ONLY_BANK", "ONLY_ENTERPRISE", "DUPLICATE", "INVALID"]


class TestV3(unittest.TestCase):
    def check_ok(self, app):
        self.assertFalse(app.exception, str(app.exception))

    def test_three_sizes_and_all_pages(self):
        app = AppTest.from_file(str(APP), default_timeout=60).run()
        self.check_ok(app)
        self.assertTrue(app.info)
        for size, (length, counts, money) in EXPECTED.items():
            with self.subTest(size=size):
                app.sidebar.selectbox[0].set_value(size).run()
                app.sidebar.button(key="run_btn").click().run()
                self.check_ok(app)
                active, p = app.session_state["run"]
                self.assertEqual(active, size)
                self.assertEqual(len(p["results"]), length)
                stats = p["statistics"]
                self.assertEqual(tuple(stats[k] for k in
                    ["total_bank", "total_enterprise", "net_discrepancy",
                     "discrepancy_outside_tolerance"]), money)
                counter = Counter(r["result_status"] for r in p["results"])
                self.assertEqual(tuple(counter[s] for s in STATUSES), counts)
                # So sánh Top-K với giá trị lớn nhất từ danh sách Merge Sort.
                self.assertEqual([r["absolute_difference"] for r in p["top_k"]],
                                 [r["absolute_difference"] for r in p["discrepancies"][:5]])
                # Kiểm tra đủ 6 trang, không ngoại lệ khi AppTest thực thi mã.
                for page in PAGES:
                    app.sidebar.radio(key="rp_navigation").set_value(page).run()
                    self.check_ok(app)
                    if page == "Kết quả đối soát":
                        app.multiselect[0].set_value(["MATCHED", "DISCREPANCY"]).run()
                        self.check_ok(app)
                        self.assertEqual(len(app.dataframe[0].value), counts[0] + counts[2])
                        app.multiselect[0].set_value(["INVALID"]).run()
                        self.check_ok(app)
                        self.assertEqual(len(app.dataframe[0].value), counts[-1])
                        app.multiselect[0].set_value([]).run()
                    elif page == "Top-K sai lệch":
                        app.number_input[0].set_value(100).run()
                        self.check_ok(app)
                        self.assertEqual(len(app.dataframe[0].value), min(100, len(p["discrepancies"])))
                        app.number_input[0].set_value(5).run()
                    elif page == "Tra cứu":
                        code = p["results"][0]["bank_id"]
                        app.text_input[0].set_value(code)
                        app.button(key="FormSubmitter:search-Tìm kiếm").click().run()
                        self.check_ok(app)
                        self.assertTrue(app.dataframe)
                    elif page == "Xuất báo cáo":
                        self.assertTrue(app.get("download_button"))
                # Xuất CSV thực và kiểm tra đủ dòng + đúng danh sách trường.
                with TemporaryDirectory() as tmp:
                    path = tt.export_csv(p["results"], Path(tmp) / "report.csv")
                    with path.open(encoding="utf-8-sig", newline="") as f:
                        reader = csv.DictReader(f)
                        self.assertEqual(reader.fieldnames, tt.RESULT_FIELDS)
                        self.assertEqual(len(list(reader)), length)
                print(f"PASS {size}: 6 trang, {length} dòng, 8 trạng thái, KPI, lọc, Top-K, tra cứu, CSV.")
        # Đổi quy mô mà chưa chạy lại không được làm mất kết quả cũ.
        app.sidebar.selectbox[0].set_value(100).run()
        self.check_ok(app)
        self.assertEqual(app.session_state["run"][0], 10000)
        self.assertTrue(app.warning)


if __name__ == "__main__":
    unittest.main(verbosity=2)
