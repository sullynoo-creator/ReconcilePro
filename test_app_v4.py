"""Kiểm thử Streamlit V4 bằng AppTest và đối chiếu pipeline từ Notebook.
Chạy: python -m unittest -v test_app_v4.py
"""
import csv
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from streamlit.testing.v1 import AppTest
import thuat_toan as tt

APP = Path(__file__).resolve().parent / "app.py"
DEMO = "Dữ liệu mô phỏng"
UPLOAD = "Nhập hai CSV"


def make_csv(rows, fields=None):
    """Tạo file nguồn UTF-8-SIG như file trong Notebook."""
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields or tt.FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8-sig")


def check_no_exception(at):
    assert not at.exception, [x.message for x in at.exception]


def start_app():
    at = AppTest.from_file(str(APP), default_timeout=90).run()
    check_no_exception(at)
    return at


def select_mode(at, mode):
    at.radio(key="rp_source").set_value(mode).run()
    check_no_exception(at)


def select_page(at, name):
    at.radio(key="rp_navigation").set_value(name).run()
    check_no_exception(at)


def upload(at, bank, ent, name1="bank.csv", name2="enterprise.csv"):
    at.file_uploader(key="bank_csv").set_value((name1, bank, "text/csv"))
    at.file_uploader(key="enterprise_csv").set_value((name2, ent, "text/csv"))
    at.run()
    check_no_exception(at)


def run(at):
    at.button(key="run_btn").click().run()
    check_no_exception(at)


class TestAppV4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b, e, _ = tt.generate_data(100, seed=42)
        cls.bank = make_csv(b)
        cls.ent = make_csv(e)

    def test_01_initial_and_missing_file(self):
        at = start_app()
        self.assertTrue(any("Chọn bộ mô phỏng" in x.value for x in at.info))
        select_mode(at, UPLOAD)
        self.assertTrue(at.button(key="run_btn").disabled)
        at.file_uploader(key="bank_csv").set_value(("bank.csv", self.bank, "text/csv")).run()
        check_no_exception(at)
        self.assertTrue(at.button(key="run_btn").disabled)

    def test_02_demo_three_scales(self):
        expected = {100:(108,66),1000:(1008,618),10000:(10008,6495)}
        at = start_app()
        for size, (count, matched) in expected.items():
            at.selectbox(key="rp_size").set_value(size).run()
            run(at)
            result = at.session_state["run"]["pipeline"]
            self.assertEqual(len(result["results"]), count)
            self.assertEqual(result["statistics"]["matched_count"], matched)

    def test_03_upload_matches_demo_and_export(self):
        at = start_app()
        run(at)
        demo = at.session_state["run"]["pipeline"]
        select_mode(at, UPLOAD)
        upload(at, self.bank, self.ent)
        run(at)
        record = at.session_state["run"]
        self.assertEqual(record["mode"], UPLOAD)
        self.assertEqual(record["pipeline"]["statistics"], demo["statistics"])
        self.assertEqual(len(record["pipeline"]["results"]), 108)
        # Dùng hàm xuất CSV thật; một lần gọi trên demo, một lần trên upload.
        with TemporaryDirectory() as folder:
            demo_file = tt.export_csv(demo["results"], Path(folder) / "demo.csv")
            upload_file = tt.export_csv(record["pipeline"]["results"], Path(folder) / "upload.csv")
            # Canonical hoá thứ tự nếu các nhóm đồng hạng có thứ tự khác nhau.
            def read(path):
                with path.open(encoding="utf-8-sig", newline="") as stream:
                    reader = csv.reader(stream)
                    header = next(reader)
                    return header, sorted(tuple(row) for row in reader)
            self.assertEqual(read(demo_file), read(upload_file))
            self.assertEqual(len(read(upload_file)[0]), 12)
        select_page(at, "Xuất báo cáo")
        self.assertTrue(record["export_name"].startswith("bao_cao_nhap_csv_"))
        button = next(x for x in at.get("download_button") if x.proto.label == "Tải báo cáo CSV")
        self.assertFalse(button.proto.disabled)

    def test_04_missing_column(self):
        at = start_app()
        select_mode(at, UPLOAD)
        upload(at, b"transaction_id,amount\nGD001,1000\n", self.ent)
        run(at)
        self.assertTrue(any("thiếu cột" in x.value for x in at.error))
        self.assertNotIn("run", at.session_state)

    def test_05_empty_and_header_only(self):
        at = start_app()
        select_mode(at, UPLOAD)
        for content, message in [(b"", "file rỗng"),
                                 ((",".join(tt.FIELDS)+"\n").encode(), "chưa có giao dịch")]:
            upload(at, content, self.ent)
            run(at)
            self.assertTrue(any(message in x.value for x in at.error))

    def test_06_bad_encoding_and_bad_row_length(self):
        at = start_app()
        select_mode(at, UPLOAD)
        for content, message in [(b"\xff\xfe\x00", "UTF-8"),
                                 ((",".join(tt.FIELDS)+"\nGD001,TK1,100\n").encode(),"sai số cột")]:
            upload(at, content, self.ent)
            run(at)
            self.assertTrue(any(message in x.value for x in at.error))

    def test_07_duplicate_and_invalid_rows(self):
        at = start_app()
        select_mode(at, UPLOAD)
        upload(at, self.bank, self.ent)
        run(at)
        result = at.session_state["run"]["pipeline"]
        self.assertEqual(sum(r["result_status"]=="DUPLICATE" for r in result["results"]), 2)
        self.assertEqual(sum(r["result_status"]=="INVALID" for r in result["results"]), 3)

    def test_08_navigation_filters_search_topk_benchmark(self):
        at = start_app()
        select_mode(at, UPLOAD)
        upload(at, self.bank, self.ent)
        run(at)
        select_page(at, "Kết quả đối soát")
        at.multiselect[0].set_value(["MATCHED"]).run()
        check_no_exception(at)
        self.assertTrue(any("66 / 108" in x.value for x in at.markdown))
        select_page(at, "Top-K sai lệch")
        self.assertTrue(any("5 /" in x.value for x in at.markdown))
        select_page(at, "Tra cứu")
        at.text_input[0].set_value("GD00001")
        next(x for x in at.button if x.label=="Tìm kiếm").click().run()
        check_no_exception(at)
        self.assertTrue(any("Tìm thấy 1" in x.value for x in at.success))
        select_page(at, "CTDL & Giải thuật")
        self.assertTrue(any("chốt 23/12/2026" in x.value for x in at.info))
        bench = [x.value for x in at.dataframe if "Nhanh hơn (lần)" in x.value.columns]
        self.assertTrue(bench)
        self.assertEqual([round(x,3) for x in bench[0]["Nhanh hơn (lần)"]],[8.089,34.653,227.615])
        select_page(at, "Xuất báo cáo")
        check_no_exception(at)

    def test_09_changed_file_blocks_stale_export(self):
        at = start_app()
        select_mode(at, UPLOAD)
        upload(at, self.bank, self.ent)
        run(at)
        select_page(at, "Xuất báo cáo")
        # File giữ nguyên tên nhưng thêm hàng mới: fingerprint phải thay đổi.
        changed = self.bank + b"NEW1,TK1,5000,2026-11-28,08:00:00,SUCCESS\r\n"
        at.file_uploader(key="bank_csv").set_value(("bank.csv", changed, "text/csv")).run()
        check_no_exception(at)
        self.assertTrue(any("lần đối soát trước" in x.value for x in at.warning))
        button = next(x for x in at.get("download_button") if x.proto.label == "Tải báo cáo CSV")
        self.assertTrue(button.proto.disabled)
        run(at)
        self.assertFalse(any("lần đối soát trước" in x.value for x in at.warning))
        button = next(x for x in at.get("download_button") if x.proto.label == "Tải báo cáo CSV")
        self.assertFalse(button.proto.disabled)

    def test_10_same_filename_and_identical_valid_data_are_allowed(self):
        row = {"transaction_id":"GD01","account_id":"TK1","amount":1000,
               "transaction_date":"2026-11-28","transaction_time":"08:00:00","status":"SUCCESS"}
        content = make_csv([row])
        at = start_app()
        select_mode(at, UPLOAD)
        upload(at, content, content, "data.csv", "data.csv")
        run(at)
        self.assertEqual(at.session_state["run"]["pipeline"]["statistics"]["matched_count"], 1)

    def test_11_input_is_report_not_source(self):
        at = start_app()
        run(at)
        result = at.session_state["run"]["pipeline"]["results"]
        with TemporaryDirectory() as folder:
            p = tt.export_csv(result, Path(folder) / "report.csv")
            select_mode(at, UPLOAD)
            upload(at, p.read_bytes(), self.ent)
            run(at)
            self.assertTrue(any("thiếu cột" in x.value for x in at.error))

    def test_12_upload_large_scales_and_compare(self):
        # 100 đã được kiểm tra riêng, bổ sung 1.000 và 10.000 từ seed=42.
        at = start_app()
        select_mode(at, UPLOAD)
        for size, count, matched in [(1000,1008,618),(10000,10008,6495)]:
            bank, ent, _ = tt.generate_data(size, seed=42)
            expected = tt.run_pipeline_from_rows(bank, ent)
            upload(at, make_csv(bank), make_csv(ent))
            run(at)
            record = at.session_state["run"]["pipeline"]
            self.assertEqual(len(record["results"]), count)
            self.assertEqual(record["statistics"]["matched_count"], matched)
            self.assertEqual(record["statistics"], expected["statistics"])
            select_page(at, "Xuất báo cáo")
            dl = next(x for x in at.get("download_button") if x.proto.label=="Tải báo cáo CSV")
            self.assertFalse(dl.proto.disabled)
            select_page(at, "Tổng quan")

    def test_13_demo_changed_size_and_switch_mode(self):
        at = start_app()
        run(at)
        select_page(at, "Xuất báo cáo")
        at.selectbox(key="rp_size").set_value(1000).run()
        check_no_exception(at)
        self.assertTrue(any("lần đối soát trước" in x.value for x in at.warning))
        dl = next(x for x in at.get("download_button") if x.proto.label=="Tải báo cáo CSV")
        self.assertTrue(dl.proto.disabled)
        select_mode(at, UPLOAD)
        self.assertTrue(at.button(key="run_btn").disabled)
        self.assertTrue(any("lần đối soát trước" in x.value for x in at.warning))


if __name__ == "__main__":
    unittest.main(verbosity=2)
