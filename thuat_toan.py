"""thuat_toan.py — TẦNG GIẢI THUẬT (mẫu chuẩn Project cuối kỳ CTDL&GT – HUB).

Quy tắc: mọi cấu trúc dữ liệu và giải thuật nằm ở file này; app.py (Streamlit) chỉ
gọi hàm và hiển thị kết quả. Notebook Colab import lại đúng file này để báo cáo,
kiểm thử và đo hiệu năng trên cùng một mã nguồn.

Dữ liệu chỉ là MÔ PHỎNG — không dùng thông tin thật của khách hàng.
"""
# Nạp thành phần từ __future__.
from __future__ import annotations
# Nạp thư viện csv.
import csv
# Nạp thư viện os.
import os
# Nạp thư viện random.
import random
# Nạp thành phần từ datetime.
from datetime import datetime, timedelta
# Nạp thành phần từ pathlib.
from pathlib import Path

# Xác định DATA_DIR phục vụ bước xử lý tiếp theo.
DATA_SIZES = (100, 1000, 10000)  # Ba quy mô chính.
DATA_DIR = Path("data")
# Xác định RESULT_DIR phục vụ bước xử lý tiếp theo.
RESULT_DIR = Path("results")

# Xác định FIELDS phục vụ bước xử lý tiếp theo.
FIELDS = [
    "transaction_id",
    "account_id",
    "amount",
    "transaction_date",
    "transaction_time",
    "status"
]

# Xác định VALID_STATUSES phục vụ bước xử lý tiếp theo.
VALID_STATUSES = ("SUCCESS", "FAILED", "PENDING")


def generate_data(n: int = 100, seed: int = 42, include_errors: bool = True):
    """Sinh dữ liệu mô phỏng 2 nguồn (bank, enterprise) từ cùng tập gốc và bảng kỳ vọng.

    Tham số:
    - n: số giao dịch gốc ban đầu (không phải tổng số dòng cuối khi include_errors=True).
    - seed: hạt ngẫu nhiên cố định (mặc định 42) để tái lập kết quả.
    - include_errors: chèn thêm ca nhiều ứng viên, nhóm trùng GD_DUP_01 và 3 dòng lỗi INVALID.
    """
    # Xác định bộ sinh ngẫu nhiên có seed cố định.
    rng = random.Random(seed)
    # Xác định danh sách giao dịch ngân hàng.
    bank_rows = []
    # Xác định danh sách giao dịch doanh nghiệp.
    enterprise_rows = []
    # Xác định danh sách kết quả kỳ vọng.
    expected_results = []

    # Kiểm tra điều kiện n <= 0.
    if n <= 0:
        # Trả kết quả cho nơi gọi hàm.
        return bank_rows, enterprise_rows, expected_results

    # Xác định base_date phục vụ bước xử lý tiếp theo.
    base_date = datetime(2026, 11, 28, 8, 0, 0)
    # Xác định accounts phục vụ bước xử lý tiếp theo.
    accounts = [f"TK{i:03d}" for i in range(1, max(10, n // 5) + 1)]

    # Duyệt range(1, n + 1) theo từng i.
    for i in range(1, n + 1):
        # Xác định mã giao dịch duy nhất.
        tx_id = f"GD{i:05d}"
        # Xác định mã tài khoản mô phỏng.
        acc_id = rng.choice(accounts)
        # Xác định số tiền giao dịch mô phỏng.
        amount = rng.randint(50, 5000) * 1000
        # Xác định thời điểm giao dịch mô phỏng.
        dt = base_date + timedelta(
            minutes=rng.randint(0, 60 * 24 * 5),
            seconds=rng.randint(0, 59),
        )
        # Xác định ngày giao dịch theo chuẩn CSV.
        tx_date = dt.strftime("%Y-%m-%d")
        # Xác định giờ giao dịch theo chuẩn CSV.
        tx_time = dt.strftime("%H:%M:%S")
        # Xác định trạng thái giao dịch.
        status = rng.choices(VALID_STATUSES, weights=[0.85, 0.10, 0.05])[0]

        # Xác định bank_record phục vụ bước xử lý tiếp theo.
        bank_record = {
            "transaction_id": tx_id,
            "account_id": acc_id,
            "amount": amount,
            "transaction_date": tx_date,
            "transaction_time": tx_time,
            "status": status,
        }

        # Xác định r phục vụ bước xử lý tiếp theo.
        r = i % 20 if n <= 20 else rng.random()

        # Kiểm tra điều kiện n <= 20 and i in (13, 14) or (n > 20 and 0.65 <= r < 0.73).
        if (n <= 20 and i in (13, 14)) or (n > 20 and 0.65 <= r < 0.73):
            # Thực hiện bank_rows.append.
            bank_rows.append(bank_record)
            # Xác định ent_record phục vụ bước xử lý tiếp theo.
            ent_record = bank_record.copy()
            # Kiểm tra điều kiện i % 2 == 0.
            if i % 2 == 0:
                # Gán ent_record['amount'] từ max(1000, amount + rng.choice([-1000, -500, 500, 1000])).
                ent_record["amount"] = max(1000, amount + rng.choice([-1000, -500, 500, 1000]))
                # Xác định note phục vụ bước xử lý tiếp theo.
                note = "Lệch tiền trong ngưỡng (<= 1.000đ)"
            else:
                # Xác định new_dt phục vụ bước xử lý tiếp theo.
                new_dt = dt + timedelta(minutes=rng.choice([-3, 2, 5]))
                # Gán ent_record['transaction_date'] từ new_dt.strftime('%Y-%m-%d').
                ent_record["transaction_date"] = new_dt.strftime("%Y-%m-%d")
                # Gán ent_record['transaction_time'] từ new_dt.strftime('%H:%M:%S').
                ent_record["transaction_time"] = new_dt.strftime("%H:%M:%S")
                # Xác định note phục vụ bước xử lý tiếp theo.
                note = "Lệch thời gian trong ngưỡng (<= 5 phút)"
            # Thực hiện enterprise_rows.append.
            enterprise_rows.append(ent_record)
            # Thực hiện expected_results.append.
            expected_results.append({
                "bank_id": tx_id,
                "enterprise_id": tx_id,
                "expected_status": "WITHIN_TOLERANCE",
                "note": note,
            })

        # Kiểm tra điều kiện n <= 20 and i in (15, 16) or (n > 20 and 0.73 <= r < 0.81).
        elif (n <= 20 and i in (15, 16)) or (n > 20 and 0.73 <= r < 0.81):
            # Thực hiện bank_rows.append.
            bank_rows.append(bank_record)
            # Xác định ent_record phục vụ bước xử lý tiếp theo.
            ent_record = bank_record.copy()
            # Xác định kind phục vụ bước xử lý tiếp theo.
            kind = i % 3
            # Kiểm tra điều kiện kind == 0.
            if kind == 0:
                # Gán ent_record['amount'] từ amount + rng.choice([5000, 10000, 50000]).
                ent_record["amount"] = amount + rng.choice([5000, 10000, 50000])
                # Xác định note phục vụ bước xử lý tiếp theo.
                note = "Lệch số tiền vượt ngưỡng (> 1.000đ)"
            # Kiểm tra điều kiện kind == 1.
            elif kind == 1:
                # Xác định new_dt phục vụ bước xử lý tiếp theo.
                new_dt = dt + timedelta(minutes=rng.randint(15, 120))
                # Gán ent_record['transaction_date'] từ new_dt.strftime('%Y-%m-%d').
                ent_record["transaction_date"] = new_dt.strftime("%Y-%m-%d")
                # Gán ent_record['transaction_time'] từ new_dt.strftime('%H:%M:%S').
                ent_record["transaction_time"] = new_dt.strftime("%H:%M:%S")
                # Xác định note phục vụ bước xử lý tiếp theo.
                note = "Lệch thời gian vượt ngưỡng (> 5 phút)"
            else:
                # Xác định other_statuses phục vụ bước xử lý tiếp theo.
                other_statuses = [s for s in VALID_STATUSES if s != status]
                # Gán ent_record['status'] từ rng.choice(other_statuses).
                ent_record["status"] = rng.choice(other_statuses)
                # Xác định note phục vụ bước xử lý tiếp theo.
                note = f"Lệch trạng thái ({status} vs {ent_record['status']})"
            # Thực hiện enterprise_rows.append.
            enterprise_rows.append(ent_record)
            # Thực hiện expected_results.append.
            expected_results.append({
                "bank_id": tx_id,
                "enterprise_id": tx_id,
                "expected_status": "DISCREPANCY",
                "note": note,
            })

        # Kiểm tra điều kiện n <= 20 and i == 17 or (n > 20 and 0.81 <= r < 0.87).
        elif (n <= 20 and i == 17) or (n > 20 and 0.81 <= r < 0.87):
            # Thực hiện bank_rows.append.
            bank_rows.append(bank_record)
            # Thực hiện expected_results.append.
            expected_results.append({
                "bank_id": tx_id,
                "enterprise_id": "",
                "expected_status": "ONLY_BANK",
                "note": "Chỉ tồn tại ở nguồn ngân hàng",
            })

        # Kiểm tra điều kiện n <= 20 and i == 18 or (n > 20 and 0.87 <= r < 0.93).
        elif (n <= 20 and i == 18) or (n > 20 and 0.87 <= r < 0.93):
            # Xác định ent_record phục vụ bước xử lý tiếp theo.
            ent_record = bank_record.copy()
            # Gán ent_record['transaction_id'] từ f'DN{i:05d}'.
            ent_record["transaction_id"] = f"DN{i:05d}"
            # Thực hiện enterprise_rows.append.
            enterprise_rows.append(ent_record)
            # Thực hiện expected_results.append.
            expected_results.append({
                "bank_id": "",
                "enterprise_id": ent_record["transaction_id"],
                "expected_status": "ONLY_ENTERPRISE",
                "note": "Chỉ tồn tại ở nguồn doanh nghiệp",
            })

        # Kiểm tra điều kiện n <= 20 and i in (19, 20) or (n > 20 and r >= 0.93).
        elif (n <= 20 and i in (19, 20)) or (n > 20 and r >= 0.93):
            # Thực hiện bank_rows.append.
            bank_rows.append(bank_record)
            # Xác định ent_record phục vụ bước xử lý tiếp theo.
            ent_record = bank_record.copy()
            # Gán ent_record['transaction_id'] từ f'DN{i:05d}'.
            ent_record["transaction_id"] = f"DN{i:05d}"
            # Xác định new_dt phục vụ bước xử lý tiếp theo.
            new_dt = dt + timedelta(minutes=rng.randint(1, 3))
            # Gán ent_record['transaction_date'] từ new_dt.strftime('%Y-%m-%d').
            ent_record["transaction_date"] = new_dt.strftime("%Y-%m-%d")
            # Gán ent_record['transaction_time'] từ new_dt.strftime('%H:%M:%S').
            ent_record["transaction_time"] = new_dt.strftime("%H:%M:%S")
            # Thực hiện enterprise_rows.append.
            enterprise_rows.append(ent_record)
            # Thực hiện expected_results.append.
            expected_results.append({
                "bank_id": tx_id,
                "enterprise_id": ent_record["transaction_id"],
                "expected_status": "REVIEW_REQUIRED",
                "note": "Khác mã nhưng cùng tài khoản, số tiền, trạng thái và gần giờ",
            })

        else:
            # Thực hiện bank_rows.append.
            bank_rows.append(bank_record)
            # Thực hiện enterprise_rows.append.
            enterprise_rows.append(bank_record.copy())
            # Thực hiện expected_results.append.
            expected_results.append({
                "bank_id": tx_id,
                "enterprise_id": tx_id,
                "expected_status": "MATCHED",
                "note": "Khớp hoàn toàn 6 trường",
            })

    # Kiểm tra điều kiện include_errors.
    if include_errors:
        # 1. Ca nhiều ứng viên tương đồng (REVIEW_REQUIRED - không tự ghép)
        multi_dt = base_date + timedelta(days=1, hours=2)
        # Xác định multi_bank phục vụ bước xử lý tiếp theo.
        multi_bank = {
            "transaction_id": f"GD{n + 1:05d}",
            "account_id": "TK999",
            "amount": 750000,
            "transaction_date": multi_dt.strftime("%Y-%m-%d"),
            "transaction_time": multi_dt.strftime("%H:%M:%S"),
            "status": "SUCCESS",
        }
        # Thực hiện bank_rows.append.
        bank_rows.append(multi_bank)
        # Duyệt (1, 2) theo từng k.
        for k in (1, 2):
            # Xác định dt_cand phục vụ bước xử lý tiếp theo.
            dt_cand = multi_dt + timedelta(minutes=k)
            # Thực hiện enterprise_rows.append.
            enterprise_rows.append({
                "transaction_id": f"DN{n + k:05d}",
                "account_id": "TK999",
                "amount": 750000,
                "transaction_date": dt_cand.strftime("%Y-%m-%d"),
                "transaction_time": dt_cand.strftime("%H:%M:%S"),
                "status": "SUCCESS",
            })
        # Thực hiện expected_results.append.
        expected_results.append({
            "bank_id": multi_bank["transaction_id"],
            "enterprise_id": f"DN{n+1:05d} | DN{n+2:05d}",
            "expected_status": "REVIEW_REQUIRED",
            "note": "Nhiều ứng viên tương đồng (cần xác minh, không tự ghép)",
        })

        # 2. Tạo nhóm trùng mã riêng GD_DUP_01 (không ảnh hưởng giao dịch gốc GD00001)
        if bank_rows:
            # Xác định dup phục vụ bước xử lý tiếp theo.
            dup = bank_rows[0].copy()
            # Gán dup['transaction_id'] từ 'GD_DUP_01'.
            dup["transaction_id"] = "GD_DUP_01"
            # Thực hiện bank_rows.append.
            bank_rows.append(dup)
            # Xác định dup2 phục vụ bước xử lý tiếp theo.
            dup2 = dup.copy()
            dup2["amount"] += 10000
            # Thực hiện bank_rows.append.
            bank_rows.append(dup2)
            # Thực hiện expected_results.append.
            expected_results.append({
                "bank_id": "GD_DUP_01",
                "enterprise_id": "",
                "expected_status": "DUPLICATE",
                "note": "BANK: hai dòng trùng mã GD_DUP_01",
            })

        # 3. Các dòng lỗi INVALID với ghi chú riêng cho từng lỗi (không điền mã giả cho mã rỗng)
        invalid_cases = [
            (
                {
                    "transaction_id": "GD_ERR_01",
                    "account_id": "TK001",
                    "amount": -50000,
                    "transaction_date": "2026-11-28",
                    "transaction_time": "10:00:00",
                    "status": "SUCCESS",
                },
                "BANK",
                "BANK: số tiền âm (-50000)",
            ),
            (
                {
                    "transaction_id": "",
                    "account_id": "TK002",
                    "amount": 200000,
                    "transaction_date": "2026-11-28",
                    "transaction_time": "10:05:00",
                    "status": "SUCCESS",
                },
                "BANK",
                "BANK: thiếu mã giao dịch (TK002, 200000, 2026-11-28 10:05:00)",
            ),
            (
                {
                    "transaction_id": "GD_ERR_03",
                    "account_id": "TK003",
                    "amount": "abc",
                    "transaction_date": "2026-13-45",
                    "transaction_time": "10:10:00",
                    "status": "UNKNOWN",
                },
                "ENTERPRISE",
                "ENTERPRISE: sai kiểu số tiền ('abc'), sai ngày (2026-13-45), sai trạng thái (UNKNOWN)",
            ),
        ]
        # Duyệt invalid_cases theo từng (inv, source, err_note).
        for inv, source, err_note in invalid_cases:
            # Kiểm tra điều kiện source == 'BANK'.
            if source == "BANK":
                # Thực hiện bank_rows.append.
                bank_rows.append(inv)
                # Thực hiện expected_results.append.
                expected_results.append({
                    "bank_id": inv["transaction_id"],
                    "enterprise_id": "",
                    "expected_status": "INVALID",
                    "note": err_note,
                })
            else:
                # Thực hiện enterprise_rows.append.
                enterprise_rows.append(inv)
                # Thực hiện expected_results.append.
                expected_results.append({
                    "bank_id": "",
                    "enterprise_id": inv["transaction_id"],
                    "expected_status": "INVALID",
                    "note": err_note,
                })

    # Thực hiện rng.shuffle.
    rng.shuffle(bank_rows)
    # Thực hiện rng.shuffle.
    rng.shuffle(enterprise_rows)
    # Trả kết quả cho nơi gọi hàm.
    return bank_rows, enterprise_rows, expected_results


def save_csv(rows: list[dict], filepath: str, fieldnames: list[str] | None = None):
    """Xuất danh sách dict ra tập tin CSV chuẩn UTF-8-SIG."""
    # Thực hiện os.makedirs.
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    # Kiểm tra điều kiện fieldnames is None.
    if fieldnames is None:
        # Xác định fieldnames phục vụ bước xử lý tiếp theo.
        fieldnames = [
            "transaction_id",
            "account_id",
            "amount",
            "transaction_date",
            "transaction_time",
            "status",
        ]
    # Quản lý tài nguyên và tự đóng khi kết thúc.
    with open(filepath, mode="w", newline="", encoding="utf-8-sig") as f:
        # Xác định writer phục vụ bước xử lý tiếp theo.
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        # Thực hiện writer.writeheader.
        writer.writeheader()
        # Thực hiện writer.writerows.
        writer.writerows(rows)

# ==============================================================================
# MODULE 2: TIỀN XỬ LÝ DỮ LIỆU & ĐỐI SOÁT CHÍNH XÁC (ĐÃ SỬA PHIẾU KT3)
# ==============================================================================
import csv                                                      # Thư viện đọc file CSV
from datetime import datetime                                   # Thư viện kiểm tra ngày giờ

VALID_STATUSES = ("SUCCESS", "FAILED", "PENDING")               # 3 trạng thái hợp lệ của giao dịch


def _lay_chuoi_sach(gia_tri):                                   # Xử lý None như chuỗi rỗng (STT 2)
    if gia_tri is None:                                         # Nếu thiếu cột hoặc giá trị là None
        return ""                                               # Trả về chuỗi rỗng, không biến thành "NONE"
    return str(gia_tri).strip()                                 # Xóa khoảng trắng hai đầu


def _chuyen_so_tien_nguyen_duong(raw_amount):                   # Chỉ bỏ dấu phẩy hàng nghìn đúng chuẩn (STT 3, 13)
    if raw_amount is None or isinstance(raw_amount, bool):      # Loại None và kiểu True/False
        # Trả kết quả cho nơi gọi hàm.
        return None
    if isinstance(raw_amount, int):                             # Nếu đã là số nguyên int
        return raw_amount if raw_amount > 0 else None           # Hợp lệ khi > 0

    chuoi = str(raw_amount).strip()                             # Chuyển sang chuỗi và bỏ khoảng trắng
    if chuoi == "":                                             # Rỗng -> không hợp lệ
        # Trả kết quả cho nơi gọi hàm.
        return None

    if "," in chuoi:                                            # Nếu có dấu phẩy: chỉ chấp nhận chuẩn hàng nghìn (VD: 500,000)
        nhom = chuoi.split(",")                                 # Tách theo dấu phẩy
        # Kiểm tra điều kiện not (nhom[0].isascii() and nhom[0].isdigit()) or len(nhom[0]) < 1 or len(nhom[0]) > 3.
        if not (nhom[0].isascii() and nhom[0].isdigit()) or len(nhom[0]) < 1 or len(nhom[0]) > 3:
            return None                                         # Nhóm đầu phải từ 1 đến 3 chữ số ASCII (0-9)
        for phan in nhom[1:]:                                   # Mỗi nhóm sau dấu phẩy phải có đúng 3 chữ số ASCII
            if not (phan.isascii() and phan.isdigit()) or len(phan) != 3:  # Loại "1,5" hoặc ký tự mũ "²"
                # Trả kết quả cho nơi gọi hàm.
                return None
        chuoi = "".join(nhom)                                   # Ghép lại thành chuỗi chữ số sạch

    if not (chuoi.isascii() and chuoi.isdigit()):               # Chỉ nhận chữ số 0-9 chuẩn (loại âm, chữ, thập phân, "²")
        # Trả kết quả cho nơi gọi hàm.
        return None
    try:
        so_tien = int(chuoi)                                    # Ép sang số nguyên int an toàn
    except ValueError:
        # Trả kết quả cho nơi gọi hàm.
        return None
    return so_tien if so_tien > 0 else None                     # Chỉ nhận số tiền nguyên dương

def load_csv(filepath):                                         # Đọc file CSV thành list[dict] — O(n)
    rows = []                                                   # Tạo list rỗng chứa dữ liệu đọc vào
    with open(filepath, "r", encoding="utf-8-sig") as f:        # Mở file CSV (utf-8-sig hỗ trợ tiếng Việt)
        reader = csv.DictReader(f)                              # Ánh xạ tên cột thành khóa dictionary
        for row in reader:                                      # Duyệt từng dòng trong file
            rows.append(dict(row))                              # Thêm vào danh sách rows
    return rows                                                 # Trả về danh sách giao dịch thô


def preprocess_data(rows, source_name="UNKNOWN"):               # Tiền xử lý 2 lượt — O(n) TB, O(n) bộ nhớ
    tam_hop_le = []                                             # Lưu dòng hợp lệ sau lượt 1
    invalids = []                                               # Lưu riêng các dòng lỗi (INVALID)
    dem_ma = {}                                                 # Đếm số lần xuất hiện của mỗi mã GD

    # --- LƯỢT 1: Chuẩn hóa và tách dòng lỗi (INVALID) ---
    for row in rows:                                            # Duyệt từng dòng — O(n)
        loi = []                                                # Danh sách lỗi của dòng hiện tại

        tx_id = _lay_chuoi_sach(row.get("transaction_id")).upper()  # Lấy mã GD, xử lý None như rỗng
        if tx_id == "":                                         # Nếu thiếu mã giao dịch
            # Thực hiện loi.append.
            loi.append("Thiếu mã giao dịch")

        acc_id = _lay_chuoi_sach(row.get("account_id")).upper() # Lấy mã tài khoản, xử lý None như rỗng
        if acc_id == "":                                        # Nếu thiếu mã tài khoản
            # Thực hiện loi.append.
            loi.append("Thiếu mã tài khoản")

        amount = _chuyen_so_tien_nguyen_duong(row.get("amount"))# Kiểm tra số tiền nguyên dương đúng chuẩn
        if amount is None:                                      # Nếu sai định dạng / âm / "1,5" / chữ / "²"
            # Thực hiện loi.append.
            loi.append("Số tiền không hợp lệ")

        tx_date = _lay_chuoi_sach(row.get("transaction_date"))  # Lấy chuỗi ngày
        tx_time = _lay_chuoi_sach(row.get("transaction_time"))  # Lấy chuỗi giờ
        dung_khuon_ngay = (                                     # Kiểm tra đúng khuôn YYYY-MM-DD (STT 18)
            len(tx_date) == 10
            and tx_date[4] == "-" and tx_date[7] == "-"
            and (tx_date[:4] + tx_date[5:7] + tx_date[8:]).isascii()
            and (tx_date[:4] + tx_date[5:7] + tx_date[8:]).isdigit()
        )
        dung_khuon_gio = (                                      # Kiểm tra đúng khuôn HH:MM:SS (STT 18)
            len(tx_time) == 8
            and tx_time[2] == ":" and tx_time[5] == ":"
            and (tx_time[:2] + tx_time[3:5] + tx_time[6:]).isascii()
            and (tx_time[:2] + tx_time[3:5] + tx_time[6:]).isdigit()
        )
        if not dung_khuon_ngay or not dung_khuon_gio:           # VD: "05/12/2026" hay "9:05:00" -> báo đúng lỗi sai định dạng
            # Thực hiện loi.append.
            loi.append("Ngày/giờ sai định dạng YYYY-MM-DD HH:MM:SS")
        else:
            try:                                                # Kiểm tra ngày giờ có tồn tại thực tế không (VD: 2026-02-30)
                # Thực hiện datetime.strptime.
                datetime.strptime(tx_date + " " + tx_time, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                # Thực hiện loi.append.
                loi.append("Ngày hoặc giờ không tồn tại")

        status = _lay_chuoi_sach(row.get("status")).upper()     # Lấy trạng thái viết hoa
        if status not in VALID_STATUSES:                        # Phải thuộc SUCCESS / FAILED / PENDING
            # Thực hiện loi.append.
            loi.append("Trạng thái không hợp lệ")

        if len(loi) > 0:                                        # Nếu có lỗi -> đưa sang invalids
            # Thực hiện invalids.append.
            invalids.append({
                "source": source_name,
                "transaction_id": tx_id if tx_id != "" else None,
                "result_status": "INVALID",
                "reason": "; ".join(loi),
                "raw_row": dict(row),
            })
            continue                                            # Bỏ qua dòng lỗi

        ban_ghi_sach = {                                        # Bản ghi sạch chuẩn 6 trường
            "transaction_id": tx_id,
            "account_id": acc_id,
            "amount": amount,
            "transaction_date": tx_date,
            "transaction_time": tx_time,
            "status": status,
        }
        tam_hop_le.append(ban_ghi_sach)                         # Thêm vào danh sách tạm
        if tx_id in dem_ma:                                     # Đếm tần suất mã giao dịch
            # Gán dem_ma[tx_id] từ dem_ma[tx_id] + 1.
            dem_ma[tx_id] = dem_ma[tx_id] + 1
        else:
            # Gán dem_ma[tx_id] từ 1.
            dem_ma[tx_id] = 1

    # --- LƯỢT 2: Cách ly toàn bộ dòng trùng mã (DUPLICATE) theo quy định nhóm ---
    valid = []                                                  # Danh sách hợp lệ duy nhất
    duplicates = []                                             # Danh sách cách ly cả 2 dòng trùng mã

    for rec in tam_hop_le:                                      # Duyệt lại danh sách tạm — O(n)
        tx_id = rec["transaction_id"]                           # Lấy mã giao dịch
        if dem_ma[tx_id] > 1:                                   # Nếu trùng mã trong cùng nguồn
            # Thực hiện duplicates.append.
            duplicates.append({
                "source": source_name,
                "transaction_id": tx_id,
                "result_status": "DUPLICATE",
                "reason": "Trùng mã giao dịch trong cùng nguồn",
                "record": rec,
            })
        else:
            valid.append(rec)                                   # Mã duy nhất -> đưa vào valid

    # Trả kết quả cho nơi gọi hàm.
    return {
        "valid": valid,
        "duplicates": duplicates,
        "invalids": invalids,
        "summary": {
            "source": source_name,
            "total_raw": len(rows),
            "valid_count": len(valid),
            "duplicate_count": len(duplicates),
            "invalid_count": len(invalids),
        },
    }


def build_index(valid_rows):                                    # Lập chỉ mục Dictionary — O(n)
    chi_muc = {}                                                # Tạo dictionary rỗng
    for row in valid_rows:                                      # Duyệt từng giao dịch hợp lệ
        chi_muc[row["transaction_id"]] = row                    # Ánh xạ mã giao dịch -> bản ghi (tra cứu O(1) TB)
    # Trả kết quả cho nơi gọi hàm.
    return chi_muc


def exact_matching(bank_valid, enterprise_valid):               # Đối soát cấp độ 1 — THUẦN O(n + m) TB (STT 4, 5)
    bank_index = build_index(bank_valid)                        # Lập chỉ mục nguồn ngân hàng — O(n)
    enterprise_index = build_index(enterprise_valid)            # Lập chỉ mục nguồn doanh nghiệp — O(m)

    bank_ids = set(bank_index.keys())                           # Tập mã ngân hàng — O(n)
    enterprise_ids = set(enterprise_index.keys())               # Tập mã doanh nghiệp — O(m)

    common_ids = bank_ids & enterprise_ids                      # Phép giao Set: mã chung — O(min(n, m)) TB
    only_bank_ids = bank_ids - enterprise_ids                   # Phép hiệu Set: chỉ có ở ngân hàng — O(n) TB
    only_enterprise_ids = enterprise_ids - bank_ids             # Phép hiệu Set: chỉ có ở doanh nghiệp — O(m) TB

    matched = []                                                # Cặp khớp hoàn toàn 6 trường (MATCHED)
    mismatched = []                                             # Cặp cùng mã có sai lệch (chuyển khâu đối soát nâng cao xét ngưỡng)
    bank_only = []                                              # Chỉ có ở ngân hàng (chuyển khâu đối soát nâng cao xét khác mã)
    enterprise_only = []                                        # Chỉ có ở doanh nghiệp (chuyển khâu đối soát nâng cao xét khác mã)

    for tx_id in common_ids:                                    # Không dùng sorted() để giữ đúng O(n + m)
        b = bank_index[tx_id]                                   # Tra cứu O(1) TB phía ngân hàng
        e = enterprise_index[tx_id]                             # Tra cứu O(1) TB phía doanh nghiệp

        khop_hoan_toan = (                                      # Kiểm tra khớp đủ 6 trường
            b["amount"] == e["amount"]
            and b["transaction_date"] == e["transaction_date"]
            and b["transaction_time"] == e["transaction_time"]
            and b["status"] == e["status"]
            and b["account_id"] == e["account_id"]
        )
        # Kiểm tra điều kiện khop_hoan_toan.
        if khop_hoan_toan:
            matched.append({"bank": b, "enterprise": e})        # Lưu cặp khớp
        else:
            mismatched.append({"bank": b, "enterprise": e})     # Lưu cặp lệch bàn giao khâu đối soát nâng cao

    for tx_id in only_bank_ids:                                 # Ghi nhận giao dịch chỉ có ở ngân hàng
        # Thực hiện bank_only.append.
        bank_only.append(bank_index[tx_id])

    for tx_id in only_enterprise_ids:                           # Ghi nhận giao dịch chỉ có ở doanh nghiệp
        # Thực hiện enterprise_only.append.
        enterprise_only.append(enterprise_index[tx_id])

    return {                                                    # Chỉ trả 4 khóa bàn giao chuẩn + thống kê (không tạo flat_results tránh trùng khâu đối soát nâng cao)
        "matched": matched,
        "mismatched": mismatched,
        "bank_only": bank_only,
        "enterprise_only": enterprise_only,
        "set_stats": {
            "common": len(common_ids),
            "matched": len(matched),
            "mismatched": len(mismatched),
            "only_bank": len(only_bank_ids),
            "only_enterprise": len(only_enterprise_ids),
        },
    }


preprocess = preprocess_data                                    # Bí danh tương thích khung Notebook
exact_match = exact_matching                                    # Bí danh tương thích khung Notebook





from datetime import datetime  # Kiểu datetime để ghép ngày + giờ và trừ hai thời điểm

# ------------------------------------------------------------ 0. CẤU HÌNH
# khâu đối soát nâng cao CHỐT (M3.02, ngày 04/12/2026): 1.000đ và 5 phút, Smart dùng chung ngưỡng với Tolerance.
# Đổi ngưỡng ở đây hoặc truyền tham số, không phải sửa code bên dưới.
AMOUNT_TOLERANCE = 1_000          # Ngưỡng lệch tiền (VND); biên "không quá" nên so bằng <=
TIME_TOLERANCE_MINUTES = 5        # Ngưỡng lệch giờ (phút); biên "không quá" nên so bằng <=

WEIGHTS = {"amount": 40, "account": 30, "time": 20, "status": 10}  # Trọng số F07, tổng 100 điểm
MIN_SCORE = 70  # Điểm tối thiểu để thành ứng viên khi dùng Weighted Scoring

# khâu đối soát nâng cao CHỐT (F07): quy tắc chính là bản cơ bản (mode="co_ban"); khi bật Weighted Scoring
# thì dùng phương án C. GOC, A, B được giữ lại để so sánh và kiểm thử (Bảng PL3.2 trong Word).
#   GOC: đúng chữ thẻ 7 "đề xuất từ 70", không bắt buộc gì (rủi ro: nhận cặp khác tài khoản)
#   A: bắt buộc cùng tài khoản, điểm >= 70
#   B: không bắt buộc gì, điểm >= 80
#   C: bắt buộc cùng tài khoản VÀ thời gian trong ngưỡng, điểm >= 70 (khuyến nghị)
PHUONG_AN = {  # Bảng cấu hình 4 phương án chấm điểm, tra theo tên phương án
    "GOC": {"bat_buoc_cung_tk": False, "bat_buoc_thoi_gian": False, "min_score": 70},  # Không điều kiện bắt buộc
    "A": {"bat_buoc_cung_tk": True, "bat_buoc_thoi_gian": False, "min_score": 70},    # Bắt buộc cùng tài khoản
    "B": {"bat_buoc_cung_tk": False, "bat_buoc_thoi_gian": False, "min_score": 80},   # Chỉ nâng điểm sàn lên 80
    "C": {"bat_buoc_cung_tk": True, "bat_buoc_thoi_gian": True, "min_score": 70},     # Bắt buộc cùng TK và giờ (khâu đối soát nâng cao chọn)
}  # Hết bảng phương án

WITHIN_TOLERANCE = "WITHIN_TOLERANCE"  # Nhãn: cùng mã, lệch nhỏ trong ngưỡng
DISCREPANCY = "DISCREPANCY"            # Nhãn: cùng mã nhưng lệch vượt ngưỡng
REVIEW_REQUIRED = "REVIEW_REQUIRED"    # Nhãn: khác mã, cần người xác minh
ONLY_BANK = "ONLY_BANK"                # Nhãn: chỉ có ở ngân hàng
ONLY_ENTERPRISE = "ONLY_ENTERPRISE"    # Nhãn: chỉ có ở doanh nghiệp


# ------------------------------------------------------------ 1. HÀM PHỤ TRỢ
def to_datetime(gd: dict) -> datetime:  # Nhận 1 giao dịch, trả về thời điểm dạng datetime
    """Ghép ngày + giờ thành datetime.

    Nhận cả 2 dạng hợp đồng dữ liệu đang tồn tại trong tài liệu nhóm:
    - thẻ 2: transaction_date (YYYY-MM-DD) + transaction_time (HH:MM:SS)
    - thẻ 7: timestamp (YYYY-MM-DD HH:MM:SS)
    So sánh trên datetime nên ca qua nửa đêm (23:58 -> 00:02 hôm sau) tự đúng.
    """
    if gd.get("timestamp"):  # Nếu dữ liệu có sẵn cột timestamp (dạng của thẻ 7)
        return datetime.strptime(gd["timestamp"], "%Y-%m-%d %H:%M:%S")  # thì đọc thẳng cột đó
    return datetime.strptime(  # Ngược lại ghép 2 cột ngày và giờ (dạng CSV của khâu sinh dữ liệu) rồi đọc
        f'{gd["transaction_date"]} {gd["transaction_time"]}', "%Y-%m-%d %H:%M:%S"  # Chuỗi ghép và khuôn định dạng
    )  # Kết thúc lời gọi strptime


def time_diff_seconds(a: dict, b: dict) -> int:  # Nhận 2 giao dịch, trả về số giây chênh lệch
    """Chênh lệch thời gian tuyệt đối, đơn vị giây."""
    return abs(int((to_datetime(a) - to_datetime(b)).total_seconds()))  # Trừ 2 thời điểm, đổi ra giây, lấy trị tuyệt đối


def make_result(bank, ent, status, reason, score=None, candidates=None) -> dict:  # Tạo 1 dòng kết quả chuẩn
    """Tạo 1 dòng kết quả theo quy chuẩn đầu ra của nhóm (thẻ 2, mục 2.5).

    Phía chưa có cặp để None, KHÔNG đặt 0 (tránh khâu phân tích tài chính tính sai lệch giả).
    amount_difference = ngân hàng - doanh nghiệp (cùng chiều với chênh lệch ròng của khâu phân tích tài chính).
    time_difference: đơn vị giây (khâu đối soát nâng cao chốt, đã báo khâu phân tích tài chính, khâu tích hợp).
    """
    co_cap = bank is not None and ent is not None  # True khi có đủ cả 2 phía để tính chênh lệch
    diff = bank["amount"] - ent["amount"] if co_cap else None  # Chênh tiền = ngân hàng - doanh nghiệp; thiếu 1 phía thì None
    return {  # Trả về dict phẳng, mọi giá trị là số/chuỗi/None để xuất CSV được
        "bank_id": bank["transaction_id"] if bank else None,  # Mã phía ngân hàng (None nếu không có)
        "enterprise_id": ent["transaction_id"] if ent else None,  # Mã phía doanh nghiệp (None nếu không có)
        "bank_amount": bank["amount"] if bank else None,  # Số tiền phía ngân hàng
        "enterprise_amount": ent["amount"] if ent else None,  # Số tiền phía doanh nghiệp
        "amount_difference": diff,  # Chênh lệch có dấu (giữ nguyên thông tin sai lệch gốc)
        "absolute_difference": abs(diff) if co_cap else None,  # Chênh lệch tuyệt đối cho khâu phân tích tài chính sắp xếp
        "time_difference": time_diff_seconds(bank, ent) if co_cap else None,  # Chênh giờ tính bằng giây
        "result_status": status,  # Nhãn kết quả (WITHIN_TOLERANCE, DISCREPANCY, ...)
        "reason": reason,  # Lý do bằng lời để người đọc hiểu vì sao có nhãn này
        "similarity_score": score,  # Điểm Weighted Scoring (None nếu không chấm)
        # Chuỗi phẳng, ví dụ "DN201 | DN202" (cùng ký hiệu expected_results.csv của khâu sinh dữ liệu;
        # export_csv của khâu tích hợp xuất được); ca khác là None
        "candidates": candidates,  # Danh sách mã ứng viên của ca mơ hồ
    }  # Hết dict kết quả


TRUONG_BAT_BUOC = ("transaction_id", "account_id", "amount", "status")  # Tuple các trường phải có trong mọi giao dịch


def kiem_tra_dau_vao(ds_giao_dich, nguon: str) -> None:  # Kiểm tra danh sách giao dịch; sai thì báo lỗi
    """Kiểm tra hợp đồng dữ liệu trước khi đối soát; sai thì báo ValueError rõ ràng
    (CLI của khâu tích hợp bắt ValueError và in thông báo, không dừng chương trình).
    - Đủ trường bắt buộc và có thời điểm (timestamp hoặc ngày + giờ đúng định dạng).
    - amount phải là số nguyên (khâu tiền xử lý và đối soát chính xác đã chuẩn hóa từ chuỗi CSV).
    - Không có mã trùng: khâu tiền xử lý và đối soát chính xác phải tách DUPLICATE trước, nếu không dict sẽ ghi đè âm thầm.
    O(k) thời gian và bộ nhớ, k = số giao dịch.
    """
    da_thay = set()  # Tập mã đã gặp, dùng set để kiểm tra trùng trong O(1)
    for g in ds_giao_dich:  # Duyệt lần lượt từng giao dịch
        thieu = [t for t in TRUONG_BAT_BUOC if t not in g]  # Liệt kê các trường bắt buộc bị thiếu
        if thieu:  # Nếu thiếu ít nhất 1 trường
            raise ValueError(f"{nguon}: giao dịch thiếu trường {thieu}")  # thì dừng và báo rõ thiếu trường nào
        ma = g["transaction_id"]  # Lấy mã giao dịch để ghi vào thông báo lỗi
        if not isinstance(g["amount"], int) or isinstance(g["amount"], bool):  # amount phải là int (bool cũng là int nên loại riêng)
            raise ValueError(f"{nguon}: amount của {ma} phải là số nguyên, đang là "  # Báo lỗi kiểu số tiền
                             f"{type(g['amount']).__name__} (cần khâu tiền xử lý và đối soát chính xác chuẩn hóa)")  # kèm tên kiểu đang sai
        try:  # Thử ghép ngày giờ để biết thời điểm có hợp lệ không
            to_datetime(g)  # Nếu thiếu cột hoặc sai định dạng sẽ phát sinh lỗi
        except (KeyError, ValueError):  # Bắt lỗi thiếu cột (KeyError) hoặc sai định dạng (ValueError)
            raise ValueError(f"{nguon}: thời điểm của {ma} thiếu hoặc sai định dạng") from None  # Đổi thành 1 thông báo dễ hiểu
        if ma in da_thay:  # Nếu mã này đã xuất hiện trước đó
            raise ValueError(f"{nguon}: mã {ma} bị trùng - khâu tiền xử lý và đối soát chính xác phải tách DUPLICATE trước khi chuyển khâu đối soát nâng cao")  # thì báo trùng mã
        da_thay.add(ma)  # Ghi nhận mã đã gặp


# ------------------------------------------------------------ 2. CẤP ĐỘ 2: TOLERANCE
def tolerance_matching(mismatched_pairs, amount_tol=AMOUNT_TOLERANCE,  # Đầu vào: các cặp cùng mã chưa khớp, ngưỡng tiền
                       time_tol_minutes=TIME_TOLERANCE_MINUTES) -> dict:  # và ngưỡng giờ (mặc định 1.000đ, 5 phút)
    """Xét các cặp CÙNG MÃ nhưng chưa khớp hoàn toàn (đầu ra 'mismatched' của khâu tiền xử lý và đối soát chính xác).

    Đạt WITHIN_TOLERANCE khi đồng thời: cùng mã, cùng tài khoản, cùng trạng thái,
    |chênh tiền| <= amount_tol, |chênh giờ| <= time_tol_minutes.
    Ngược lại giữ DISCREPANCY và ghi lý do. Không xóa thông tin sai lệch gốc.

    Đầu vào: list các cặp (bank, enterprise) dạng tuple hoặc dict {"bank":..,"enterprise":..}
    Trả về: {"within_tolerance": [...], "discrepancy": [...]}
    Độ phức tạp: O(p) thời gian, O(p) bộ nhớ đầu ra, p = số cặp.
    """
    cac_cap = [(c["bank"], c["enterprise"]) if isinstance(c, dict) else tuple(c)  # Đưa mọi cặp về dạng tuple (bank, ent)
               for c in mismatched_pairs]  # dù khâu tiền xử lý và đối soát chính xác gửi dạng dict hay tuple
    kiem_tra_dau_vao([b for b, _ in cac_cap], "mismatched (phía ngân hàng)")  # Kiểm tra dữ liệu phía ngân hàng
    kiem_tra_dau_vao([e for _, e in cac_cap], "mismatched (phía doanh nghiệp)")  # Kiểm tra dữ liệu phía doanh nghiệp

    trong_nguong, sai_lech = [], []  # Hai danh sách kết quả: trong ngưỡng và sai lệch
    for b, e in cac_cap:  # Xét từng cặp: b là ngân hàng, e là doanh nghiệp

        ly_do = []  # Danh sách các tiêu chí KHÔNG đạt của cặp này
        if b["transaction_id"] != e["transaction_id"]:  # Tolerance chỉ dành cho cặp cùng mã
            ly_do.append("khác mã (không thuộc phạm vi Tolerance)")  # nên khác mã thì ghi lý do
        if b["account_id"] != e["account_id"]:  # So tài khoản
            ly_do.append("khác tài khoản")  # Khác tài khoản thì không được coi là trong ngưỡng
        if b["status"] != e["status"]:  # So trạng thái giao dịch
            ly_do.append(f'khác trạng thái ({b["status"]}/{e["status"]})')  # Ghi rõ 2 trạng thái khác nhau
        chenh_tien = abs(b["amount"] - e["amount"])  # Độ lệch tiền tuyệt đối
        if chenh_tien > amount_tol:  # Vượt ngưỡng (đúng bằng ngưỡng vẫn đạt vì chỉ loại khi >)
            ly_do.append(f"lệch tiền {chenh_tien:,} > {amount_tol:,}")  # Ghi mức lệch và ngưỡng
        chenh_giay = time_diff_seconds(b, e)  # Độ lệch thời gian tính bằng giây
        if chenh_giay > time_tol_minutes * 60:  # Đổi ngưỡng phút ra giây rồi so
            ly_do.append(f"lệch giờ {chenh_giay} giây > {time_tol_minutes} phút")  # Ghi mức lệch giờ

        if ly_do:  # Có ít nhất 1 tiêu chí không đạt
            sai_lech.append(make_result(b, e, DISCREPANCY, "; ".join(ly_do)))  # thì giữ DISCREPANCY kèm mọi lý do
        else:  # Đạt đủ 5 tiêu chí
            mo_ta = f"trong ngưỡng: lệch tiền {chenh_tien:,}đ, lệch giờ {chenh_giay} giây"  # Mô tả mức lệch thực tế
            trong_nguong.append(make_result(b, e, WITHIN_TOLERANCE, mo_ta))  # Ghi WITHIN_TOLERANCE, vẫn giữ chênh lệch gốc
    return {"within_tolerance": trong_nguong, "discrepancy": sai_lech}  # Trả về 2 nhóm kết quả


# ------------------------------------------------------------ 3. CẤP ĐỘ 3: SMART
def calculate_similarity(b: dict, e: dict, amount_tol=AMOUNT_TOLERANCE,  # Chấm điểm tương đồng giữa 2 giao dịch
                         time_tol_minutes=TIME_TOLERANCE_MINUTES, weights=None):  # weights=None nghĩa là dùng WEIGHTS mặc định
    """Weighted Scoring: cộng trọng số của từng tiêu chí ĐẠT (đạt/không đạt).

    Trả về tuple (điểm, chi_tiết). Điểm là quy tắc giả định, KHÔNG phải xác suất.
    O(1) cho mỗi cặp.
    """
    w = weights or WEIGHTS  # Lấy bảng trọng số truyền vào, nếu không có thì dùng mặc định
    dat = {  # Dict ghi từng tiêu chí đạt (True) hay không đạt (False)
        "amount": abs(b["amount"] - e["amount"]) <= amount_tol,  # Lệch tiền trong ngưỡng
        "account": b["account_id"] == e["account_id"],  # Cùng tài khoản
        "time": time_diff_seconds(b, e) <= time_tol_minutes * 60,  # Lệch giờ trong ngưỡng
        "status": b["status"] == e["status"],  # Cùng trạng thái
    }  # Hết dict tiêu chí
    diem = sum(w[k] for k, ok in dat.items() if ok)  # Cộng trọng số của các tiêu chí đạt
    return diem, dat  # Trả về tuple (điểm, chi tiết đạt/không đạt)


def smart_matching(bank_only, enterprise_only, amount_tol=AMOUNT_TOLERANCE,  # Đầu vào: giao dịch chưa có cặp ở 2 phía
                   time_tol_minutes=TIME_TOLERANCE_MINUTES, mode="co_ban",  # Ngưỡng giờ; chế độ cơ bản hoặc weighted
                   phuong_an="C", da_xac_nhan=None) -> dict:  # Phương án chấm điểm; tập mã đã xác nhận
    """Tìm ứng viên KHÁC MÃ giữa bank_only và enterprise_only. Chỉ ĐỀ XUẤT.

    mode="co_ban"  : cùng tài khoản + cùng trạng thái + tiền và giờ trong ngưỡng (bản bắt buộc).
    mode="weighted": dùng calculate_similarity() theo phương án A/B/C (bản mở rộng).
    da_xac_nhan    : set mã giao dịch đã nằm trong cặp xác nhận -> không ghép lại.

    Quy tắc mơ hồ: một giao dịch ngân hàng có > 1 ứng viên, HOẶC một giao dịch doanh nghiệp
    bị > 1 giao dịch ngân hàng cùng chọn -> REVIEW_REQUIRED nhưng KHÔNG tạo cặp, không tự chọn
    (kể cả khi điểm cao nhất bằng nhau hay khác nhau).
    Mỗi giao dịch xuất hiện đúng 1 lần trong kết quả -> khâu phân tích tài chính không tính trùng.

    Trả về dict: suggestions (cặp đề xuất), ambiguous (từng giao dịch mơ hồ),
    bank_only, enterprise_only (còn lại), skipped_confirmed, candidates (tuple).
    """
    kiem_tra_dau_vao(bank_only, "bank_only")  # Kiểm tra dữ liệu phía ngân hàng
    kiem_tra_dau_vao(enterprise_only, "enterprise_only")  # Kiểm tra dữ liệu phía doanh nghiệp
    ma_chung = {g["transaction_id"] for g in bank_only} & {g["transaction_id"] for g in enterprise_only}  # Giao 2 tập mã (Set)
    if ma_chung:  # Có mã nằm ở cả 2 phía là sai luồng: cặp cùng mã phải xử lý ở Exact/Tolerance
        raise ValueError(f"Mã {sorted(ma_chung)} có ở cả hai nguồn - phải thuộc Exact/Tolerance, không phải Smart")  # Báo lỗi
    da_xac_nhan = set(da_xac_nhan or ())  # Đổi về set (None thành set rỗng) để kiểm tra O(1)
    bo_qua = [g for g in bank_only + enterprise_only if g["transaction_id"] in da_xac_nhan]  # Giao dịch đã xác nhận: bỏ qua
    banks = [g for g in bank_only if g["transaction_id"] not in da_xac_nhan]  # Giao dịch ngân hàng còn cần xét
    ents = [g for g in enterprise_only if g["transaction_id"] not in da_xac_nhan]  # Giao dịch doanh nghiệp còn cần xét

    cfg = PHUONG_AN[phuong_an]  # Lấy cấu hình của phương án đang dùng (A/B/C/GOC)
    # Bước 1: lập chỉ mục doanh nghiệp theo KHÓA KẾT HỢP dạng tuple -> chỉ so trong "nhóm"
    # có thể khớp, thay vì so với toàn bộ m giao dịch.
    def khoa(g):  # Hàm con: tạo khóa nhóm cho 1 giao dịch
        if mode == "co_ban":  # Bản cơ bản bắt buộc cùng tài khoản và cùng trạng thái
            return (g["account_id"], g["status"])        # nên khóa là tuple (tài khoản, trạng thái): băm được, bất biến
        if cfg["bat_buoc_cung_tk"]:  # Phương án A, C chỉ bắt buộc cùng tài khoản
            return (g["account_id"],)  # nên khóa là tuple 1 phần tử (tài khoản)
        return ()                                       # Phương án GOC, B không bắt buộc gì: mọi giao dịch chung 1 nhóm

    chi_muc: dict[tuple, list[dict]] = {}  # Dictionary: khóa tuple -> danh sách giao dịch doanh nghiệp cùng nhóm
    for e in ents:  # Duyệt từng giao dịch doanh nghiệp
        chi_muc.setdefault(khoa(e), []).append(e)  # Tạo nhóm nếu chưa có, rồi thêm giao dịch vào nhóm

    # Bước 2: tìm ứng viên cho từng giao dịch ngân hàng
    ung_vien: dict[str, list[tuple]] = {}   # Mã ngân hàng -> danh sách tuple (điểm, mã ngân hàng, mã doanh nghiệp)
    bi_chon: dict[str, int] = {}            # Mã doanh nghiệp -> số giao dịch ngân hàng đã chọn nó (phát hiện tranh chấp)
    for b in banks:  # Xét từng giao dịch ngân hàng
        ds = []  # Danh sách ứng viên của giao dịch b
        for e in chi_muc.get(khoa(b), []):  # Chỉ so với các giao dịch cùng nhóm khóa (không so toàn bộ)
            diem, dat = calculate_similarity(b, e, amount_tol, time_tol_minutes)  # Chấm điểm và lấy chi tiết tiêu chí
            if mode == "co_ban":  # Bản cơ bản
                hop_le = dat["amount"] and dat["time"]   # chỉ cần tiền và giờ trong ngưỡng (TK, trạng thái đã khớp nhờ khóa)
            else:  # Bản weighted
                hop_le = diem >= cfg["min_score"] and (dat["time"] or not cfg["bat_buoc_thoi_gian"])  # Đủ điểm sàn và thỏa điều kiện giờ (nếu bắt buộc)
            if hop_le:  # Nếu e đạt điều kiện ứng viên
                ds.append((diem, b["transaction_id"], e["transaction_id"]))  # thì lưu thành tuple ứng viên
        ds.sort(key=lambda t: (-t[0], t[2]))     # Sắp ứng viên: điểm giảm dần, cùng điểm thì theo mã tăng dần
        ung_vien[b["transaction_id"]] = ds  # Lưu danh sách ứng viên của b
        for _, _, ma_e in ds:  # Với mỗi giao dịch doanh nghiệp được b chọn
            bi_chon[ma_e] = bi_chon.get(ma_e, 0) + 1  # tăng số lần bị chọn lên 1

    # Bước 3: phân loại duy nhất / mơ hồ / không có ứng viên
    ent_theo_ma = {e["transaction_id"]: e for e in ents}  # Dictionary mã -> giao dịch doanh nghiệp để lấy nhanh theo mã
    de_xuat, mo_ho, con_bank = [], [], []  # 3 danh sách: cặp đề xuất, ca mơ hồ, ngân hàng không có ứng viên
    ent_da_dung: set[str] = set()  # Tập mã doanh nghiệp đã nằm trong cặp đề xuất (một-một)
    ent_mo_ho: dict[str, list[str]] = {}  # Mã doanh nghiệp -> các mã ngân hàng đã chọn nó trong ca mơ hồ
    for b in banks:  # Phân loại từng giao dịch ngân hàng
        ds = ung_vien[b["transaction_id"]]  # Lấy danh sách ứng viên của b
        if not ds:  # Không có ứng viên nào
            con_bank.append(make_result(b, None, ONLY_BANK, "không có ứng viên khác mã"))  # Giữ ONLY_BANK, phía kia là None
            continue  # Sang giao dịch ngân hàng tiếp theo
        if len(ds) == 1 and bi_chon[ds[0][2]] == 1:  # Đúng 1 ứng viên VÀ ứng viên đó không bị ai khác chọn
            diem, _, ma_e = ds[0]  # Lấy điểm và mã doanh nghiệp của ứng viên duy nhất
            ent_da_dung.add(ma_e)  # Đánh dấu giao dịch doanh nghiệp đã dùng
            de_xuat.append(make_result(b, ent_theo_ma[ma_e], REVIEW_REQUIRED,  # Tạo cặp đề xuất REVIEW_REQUIRED
                                       "ứng viên duy nhất khác mã - cần xác minh", diem))  # kèm lý do và điểm
            continue  # Sang giao dịch ngân hàng tiếp theo
        ma_ung_vien = [t[2] for t in ds]  # Còn lại là ca mơ hồ: lấy danh sách mã ứng viên
        ly_do = (f"{len(ds)} ứng viên - không tự chọn" if len(ds) > 1  # Nhiều ứng viên thì ghi số ứng viên
                 else f"tranh chấp: {ma_ung_vien[0]} cũng là ứng viên của giao dịch khác")  # 1 ứng viên nhưng bị tranh
        mo_ho.append(make_result(b, None, REVIEW_REQUIRED, ly_do,  # Ghi REVIEW_REQUIRED nhưng KHÔNG ghép cặp
                                 candidates=" | ".join(ma_ung_vien)))  # liệt kê ứng viên dạng "DN1 | DN2"
        for t in ds:  # Với mỗi ứng viên trong ca mơ hồ
            ent_mo_ho.setdefault(t[2], []).append(t[1])  # ghi lại giao dịch ngân hàng nào đã chọn nó

    con_ent = []  # Danh sách giao dịch doanh nghiệp không có ứng viên
    for e in ents:  # Phân loại từng giao dịch doanh nghiệp
        ma = e["transaction_id"]  # Mã của giao dịch doanh nghiệp
        if ma in ent_da_dung:  # Đã nằm trong cặp đề xuất
            continue  # thì đã có dòng kết quả, bỏ qua để không tính trùng
        if ma in ent_mo_ho:  # Là ứng viên trong ca mơ hồ
            mo_ho.append(make_result(None, e, REVIEW_REQUIRED,  # Ghi REVIEW_REQUIRED cho phía doanh nghiệp
                                     "là ứng viên của: " + ", ".join(ent_mo_ho[ma]),  # Lý do: là ứng viên của mã ngân hàng nào
                                     candidates=" | ".join(ent_mo_ho[ma])))  # Liệt kê các mã ngân hàng liên quan
        else:  # Không ai chọn
            con_ent.append(make_result(None, e, ONLY_ENTERPRISE, "không có ứng viên khác mã"))  # Giữ ONLY_ENTERPRISE

    tat_ca_ung_vien = [t for ds in ung_vien.values() for t in ds]  # Gom mọi tuple ứng viên để kiểm tra và giải thích
    return {"suggestions": de_xuat, "ambiguous": mo_ho, "bank_only": con_bank,  # Trả về các nhóm kết quả
            "enterprise_only": con_ent, "skipped_confirmed": bo_qua,  # gồm cả giao dịch đã bỏ qua
            "candidates": tat_ca_ung_vien}  # và toàn bộ ứng viên


# ------------------------------------------------------------ 4. HÀM BỌC CHO TÍCH HỢP
def advanced_match(exact: dict, amount_limit=AMOUNT_TOLERANCE, minutes=TIME_TOLERANCE_MINUTES,  # Nhận đầu ra của khâu tiền xử lý và đối soát chính xác và ngưỡng
                   mode="co_ban", phuong_an="C") -> dict:  # Chế độ và phương án mặc định do khâu đối soát nâng cao chốt
    """Nhận đầu ra exact của khâu tiền xử lý và đối soát chính xác {matched, mismatched, bank_only, enterprise_only}
    rồi chạy Tolerance -> Smart. Tên/tham số theo thẻ 7 để khâu tích hợp gọi được.
    Mã đã khớp (MATCHED) hoặc trong ngưỡng được coi là đã xác nhận, không ghép lại.
    """
    tol = tolerance_matching(exact.get("mismatched", []), amount_limit, minutes)  # Cấp 2: xét các cặp cùng mã chưa khớp
    da_xac_nhan = set()  # Tập mã đã được xác nhận ghép cặp
    for cap in exact.get("matched", []):  # Duyệt các cặp MATCHED của khâu tiền xử lý và đối soát chính xác
        b, e = (cap["bank"], cap["enterprise"]) if isinstance(cap, dict) else cap  # Lấy 2 giao dịch của cặp (dict hoặc tuple)
        da_xac_nhan.update({b["transaction_id"], e["transaction_id"]})  # Thêm cả 2 mã vào tập đã xác nhận
    for r in tol["within_tolerance"]:  # Duyệt các cặp WITHIN_TOLERANCE vừa tìm được
        da_xac_nhan.update({r["bank_id"], r["enterprise_id"]})  # Cũng coi là đã xác nhận, không ghép lại
    sm = smart_matching(exact.get("bank_only", []), exact.get("enterprise_only", []),  # Cấp 3: tìm ứng viên khác mã
                        amount_limit, minutes, mode, phuong_an, da_xac_nhan)  # với cùng ngưỡng và tập đã xác nhận
    return {"tolerance": tol["within_tolerance"], "remaining_mismatched": tol["discrepancy"],  # Gộp kết quả cấp 2
            "suggestions": sm["suggestions"], "ambiguous": sm["ambiguous"],  # và kết quả cấp 3
            "bank_only": sm["bank_only"], "enterprise_only": sm["enterprise_only"],  # các giao dịch còn thiếu cặp
            "skipped_confirmed": sm["skipped_confirmed"], "candidates": sm["candidates"]}  # thông tin phụ để kiểm tra


MATCHED = "MATCHED"  # Nhãn của cặp khớp hoàn toàn ở cấp 1


def combine_results(exact: dict, advanced: dict) -> list:  # Gộp cấp 1 và Module 3 thành 1 danh sách phẳng
    """M3.08 – Tổng hợp kết quả đa cấp độ thành MỘT danh sách phẳng để khâu phân tích tài chính, khâu kiểm thử và thực nghiệm, khâu tích hợp dùng.
    Mỗi cặp hoặc giao dịch xuất hiện đúng một dòng (không tính trùng); mọi giá trị đều phẳng
    nên export_csv() của khâu tích hợp xuất được. Không gồm DUPLICATE/INVALID (khâu tiền xử lý và đối soát chính xác lưu riêng).
    O(r) thời gian và bộ nhớ, r = tổng số dòng.
    """
    dong = []  # Danh sách dòng kết quả cuối
    for cap in exact.get("matched", []):  # Duyệt các cặp MATCHED của khâu tiền xử lý và đối soát chính xác
        b, e = (cap["bank"], cap["enterprise"]) if isinstance(cap, dict) else cap  # Lấy 2 giao dịch của cặp
        dong.append(make_result(b, e, MATCHED, "khớp hoàn toàn (cấp 1)"))  # Tạo dòng MATCHED theo cùng định dạng
    for khoa_kq in ("tolerance", "remaining_mismatched", "suggestions", "ambiguous",  # Lần lượt các nhóm kết quả
                    "bank_only", "enterprise_only"):  # của Module 3
        dong.extend(advanced.get(khoa_kq, []))  # Nối các dòng của nhóm đó vào danh sách cuối
    return dong  # Trả về danh sách phẳng, mỗi giao dịch 1 dòng


def dem_trang_thai(kq: dict) -> dict:  # Đếm số dòng theo nhãn kết quả
    """Đếm số dòng theo result_status (để đối chiếu kết quả kỳ vọng)."""
    dem = {}  # Dictionary: nhãn -> số lượng
    for khoa_kq in ("tolerance", "remaining_mismatched", "suggestions", "ambiguous",  # Duyệt các nhóm kết quả
                    "bank_only", "enterprise_only"):  # của Module 3
        for r in kq.get(khoa_kq, []):  # Duyệt từng dòng trong nhóm
            dem[r["result_status"]] = dem.get(r["result_status"], 0) + 1  # Tăng bộ đếm của nhãn tương ứng
    return dem  # Trả về bảng đếm

# PHÂN TÍCH TÀI CHÍNH

def _unpack_pair(pair):
    """Hỗ trợ cả cặp dạng dict và tuple từ khâu tiền xử lý và đối soát chính xác."""
    if isinstance(pair, dict):                         # Kiểm tra dữ liệu cặp giao dịch có phải Dictionary không.
        return pair["bank"], pair["enterprise"]        # Lấy giao dịch ngân hàng và doanh nghiệp từ Dictionary.
    return pair[0], pair[1]                            # Nếu là Tuple thì lấy phần tử thứ nhất và thứ hai.


def financial_summary(bank, enterprise, exact, advanced):
    """
    Phân tích tài chính dựa trên:
    - bank, enterprise: dữ liệu hợp lệ của khâu tiền xử lý và đối soát chính xác
    - exact: kết quả Exact Matching của khâu tiền xử lý và đối soát chính xác
    - advanced: kết quả Tolerance/Smart Matching của khâu đối soát nâng cao
    """

    # M4.01: TÍNH TỔNG TIỀN CỦA HAI NGUỒN
    total_bank = sum(row["amount"] for row in bank)                 # Cộng số tiền của tất cả giao dịch ngân hàng.
    total_enterprise = sum(row["amount"] for row in enterprise)     # Cộng số tiền của tất cả giao dịch doanh nghiệp.

    # M4.02: TÍNH CHÊNH LỆCH RÒNG
    net_discrepancy = total_bank - total_enterprise                 # Lấy tổng tiền ngân hàng trừ tổng tiền doanh nghiệp.

    # M4.03: TÍNH TỔNG SAI LỆCH TUYỆT ĐỐI CỦA CÁC CẶP CÙNG MÃ
    same_code_pairs = (                                             # Tạo danh sách các cặp giao dịch cùng mã.
        exact.get("matched", []) +                                  # Lấy các cặp đã khớp hoàn toàn.
        exact.get("mismatched", [])                                 # Lấy các cặp cùng mã nhưng có sai lệch.
    )

    absolute_discrepancy = 0                                       # Khởi tạo tổng sai lệch tuyệt đối bằng 0.

    for pair in same_code_pairs:                                    # Duyệt qua từng cặp giao dịch cùng mã.
        b, e = _unpack_pair(pair)                                   # Tách giao dịch ngân hàng và doanh nghiệp.
        absolute_discrepancy += abs(b["amount"] - e["amount"])      # Cộng giá trị tuyệt đối chênh lệch số tiền.

    # M4.04: TÍNH TỶ LỆ KHỚP HOÀN TOÀN THEO NGUỒN NGÂN HÀNG
    matched_count = len(exact.get("matched", []))                   # Đếm số cặp giao dịch khớp hoàn toàn.
    bank_count = len(bank)                                          # Đếm tổng số giao dịch hợp lệ của ngân hàng.

    matching_rate = (                                               # Tính tỷ lệ khớp hoàn toàn theo phần trăm.
        matched_count / bank_count * 100                            # Lấy số cặp khớp chia tổng giao dịch ngân hàng rồi nhân 100.
        if bank_count > 0 else None                                 # Nếu không có giao dịch thì trả về None để tránh chia cho 0.
    )

    # M4.05: THỐNG KÊ SỐ LƯỢNG THEO TRẠNG THÁI
    status_counts = {"MATCHED": matched_count}                       # Khởi tạo thống kê với số giao dịch khớp hoàn toàn.

    for group in (                                                  # Duyệt qua các nhóm kết quả từ khâu đối soát nâng cao.
        "tolerance",                                                # Nhóm giao dịch được chấp nhận trong ngưỡng sai lệch.
        "remaining_mismatched",                                     # Nhóm giao dịch còn sai lệch sau khi đối chiếu.
        "suggestions",                                              # Nhóm giao dịch được đề xuất ghép cặp.
        "ambiguous",                                                # Nhóm giao dịch có nhiều khả năng ghép cặp.
        "bank_only",                                                # Nhóm giao dịch chỉ xuất hiện ở ngân hàng.
        "enterprise_only"                                           # Nhóm giao dịch chỉ xuất hiện ở doanh nghiệp.
    ):
        for row in advanced.get(group, []):                         # Duyệt từng giao dịch trong nhóm hiện tại.
            status = row["result_status"]                           # Lấy trạng thái của giao dịch.
            status_counts[status] = status_counts.get(status, 0) + 1 # Tăng số lượng của trạng thái tương ứng lên 1.

    # TÍNH TỔNG SAI LỆCH CÒN LẠI SAU KHI ĐỐI CHIẾU TOLERANCE
    discrepancy_outside_tolerance = sum(                            # Tính tổng sai lệch tuyệt đối của các giao dịch còn lệch.
        row["absolute_difference"] or 0                             # Lấy sai lệch tuyệt đối; nếu giá trị rỗng thì tính bằng 0.
        for row in advanced.get("remaining_mismatched", [])         # Chỉ lấy các giao dịch thuộc nhóm còn sai lệch.
    )

    # THỐNG KÊ GIÁ TRỊ GIAO DỊCH CHƯA CÓ CẶP XÁC NHẬN
    unresolved_groups = (                                           # Khai báo các nhóm cần thống kê riêng.
        "suggestions",                                              # Nhóm giao dịch được đề xuất ghép cặp.
        "ambiguous",                                                # Nhóm giao dịch chưa xác định được cặp phù hợp.
        "bank_only",                                                # Nhóm chỉ có dữ liệu ngân hàng.
        "enterprise_only"                                           # Nhóm chỉ có dữ liệu doanh nghiệp.
    )

    unmatched_bank_amount = 0                                      # Khởi tạo tổng tiền chưa xác nhận phía ngân hàng.
    unmatched_enterprise_amount = 0                                # Khởi tạo tổng tiền chưa xác nhận phía doanh nghiệp.

    for group in unresolved_groups:                                # Duyệt từng nhóm giao dịch chưa xác nhận.
        for row in advanced.get(group, []):                        # Duyệt từng giao dịch trong nhóm.
            if row.get("bank_amount") is not None:                 # Kiểm tra giao dịch có số tiền phía ngân hàng không.
                unmatched_bank_amount += row["bank_amount"]       # Cộng số tiền chưa xác nhận phía ngân hàng.

            if row.get("enterprise_amount") is not None:           # Kiểm tra giao dịch có số tiền phía doanh nghiệp không.
                unmatched_enterprise_amount += row["enterprise_amount"] # Cộng số tiền chưa xác nhận phía doanh nghiệp.

    return {                                                       # Trả về toàn bộ kết quả phân tích tài chính.
        "total_bank": total_bank,                                  # Tổng giá trị giao dịch ngân hàng.
        "total_enterprise": total_enterprise,                      # Tổng giá trị giao dịch doanh nghiệp.
        "net_discrepancy": net_discrepancy,                        # Chênh lệch ròng giữa hai nguồn.
        "absolute_discrepancy": absolute_discrepancy,              # Tổng sai lệch tuyệt đối của các cặp cùng mã.
        "discrepancy_outside_tolerance": discrepancy_outside_tolerance, # Tổng sai lệch còn lại ngoài ngưỡng Tolerance.
        "matching_rate": matching_rate,                            # Tỷ lệ khớp hoàn toàn.
        "matched_count": matched_count,                            # Số lượng giao dịch khớp hoàn toàn.
        "bank_valid_count": bank_count,                            # Tổng số giao dịch ngân hàng hợp lệ.
        "status_counts": status_counts,                            # Thống kê số lượng theo từng trạng thái.
        "unmatched_bank_amount": unmatched_bank_amount,            # Tổng tiền chưa xác nhận phía ngân hàng.
        "unmatched_enterprise_amount": unmatched_enterprise_amount # Tổng tiền chưa xác nhận phía doanh nghiệp.
    }


def calculate_statistics(bank, enterprise, exact, advanced):
    return financial_summary(bank, enterprise, exact, advanced)    # Gọi hàm phân tích tài chính để lấy kết quả thống kê.

# M4.06 - PHÂN LOẠI MỨC ĐỘ ƯU TIÊN

LOW_THRESHOLD = 10_000       # Ngưỡng sai lệch ưu tiên thấp (VND).
MEDIUM_THRESHOLD = 100_000   # Ngưỡng sai lệch ưu tiên trung bình (VND).

def classify_priority(transaction):
    """Phân loại giao dịch theo mức sai lệch tuyệt đối."""

    difference = transaction.get("absolute_difference")  # Lấy sai lệch tuyệt đối.

    if difference is None:  # Giao dịch chưa có cặp xác nhận.
        return "REVIEW"  # Yêu cầu kiểm tra thủ công.

    if difference <= LOW_THRESHOLD:  # Sai lệch không vượt 10.000 đồng.
        return "LOW"  # Mức ưu tiên thấp.

    elif difference <= MEDIUM_THRESHOLD:  # Sai lệch từ trên 10.000 đến 100.000 đồng.
        return "MEDIUM"  # Mức ưu tiên trung bình.

    else:  # Sai lệch vượt 100.000 đồng.
        return "HIGH"  # Mức ưu tiên cao.


def classify_transactions(data):
    """Phân loại mức ưu tiên cho toàn bộ danh sách giao dịch."""

    result = []  # Tạo danh sách kết quả mới.

    for transaction in data:  # Duyệt từng giao dịch.
        row = transaction.copy()  # Sao chép dữ liệu ban đầu.
        row["priority"] = classify_priority(transaction)  # Thêm mức ưu tiên.
        result.append(row)  # Lưu giao dịch đã phân loại.

    return result  # Trả về danh sách kết quả.


# M4.07 - MERGE SORT

def _get_abs_diff(row):
    """Đọc trường sai lệch theo chuẩn dữ liệu của nhóm."""
    value = row.get("absolute_difference")          # Lấy giá trị sai lệch tuyệt đối của giao dịch.

    # Hỗ trợ tên abs_diff nếu adapter khâu tích hợp sử dụng
    if value is None:                               # Kiểm tra nếu không tìm thấy trường absolute_difference.
        value = row.get("abs_diff")                 # Thử lấy giá trị từ trường abs_diff.
    return value                                    # Trả về giá trị sai lệch tìm được.


def merge_sort(rows):
    """Sắp xếp danh sách theo absolute_difference giảm dần. Các dòng không có cặp xác nhận (None) được đưa xuống cuối."""

    if len(rows) <= 1:                              # Nếu danh sách có 0 hoặc 1 phần tử thì không cần sắp xếp.
        return rows.copy()                          # Trả về bản sao của danh sách ban đầu.

    mid = len(rows) // 2                            # Tìm vị trí chính giữa để chia danh sách thành hai nửa.

    left = merge_sort(rows[:mid])                   # Gọi đệ quy để sắp xếp nửa bên trái.
    right = merge_sort(rows[mid:])                  # Gọi đệ quy để sắp xếp nửa bên phải.

    result = []                                     # Tạo danh sách rỗng để lưu kết quả sau khi trộn.
    i = 0                                           # Khởi tạo vị trí duyệt nửa bên trái.
    j = 0                                           # Khởi tạo vị trí duyệt nửa bên phải.

    def priority(row):
        value = _get_abs_diff(row)                  # Lấy giá trị sai lệch tuyệt đối của một giao dịch.
        # Trả kết quả cho nơi gọi hàm.
        return (
            value is not None,                      # Ưu tiên giao dịch có giá trị sai lệch xác định.
            value if value is not None else 0       # So sánh theo giá trị sai lệch; None được xem là 0.
        )

    while i < len(left) and j < len(right):         # Lặp khi cả hai nửa vẫn còn phần tử chưa xét.
        if priority(left[i]) >= priority(right[j]): # So sánh độ ưu tiên của hai phần tử hiện tại.
            result.append(left[i])                  # Đưa phần tử có sai lệch lớn hơn vào kết quả trước.
            i += 1                                  # Chuyển sang phần tử tiếp theo của nửa trái.
        else:                                       # Nếu phần tử bên phải có độ ưu tiên cao hơn.
            result.append(right[j])                 # Đưa phần tử bên phải vào kết quả.
            j += 1                                  # Chuyển sang phần tử tiếp theo của nửa phải.

    result.extend(left[i:])                         # Thêm các phần tử còn lại của nửa trái.
    result.extend(right[j:])                        # Thêm các phần tử còn lại của nửa phải.

    return result                                   # Trả về danh sách đã sắp xếp giảm dần.


# M4.08 - HEAP VÀ TOP-K

import heapq                                        # Nhập thư viện heapq để sử dụng cấu trúc Min-Heap.

def get_top_k(data, k=5):
    """Lấy k giao dịch có sai lệch tuyệt đối lớn nhất bằng cấu trúc dữ liệu Min-Heap."""

    if k <= 0:                                      # Kiểm tra số lượng phần tử cần lấy.
        return []                                   # Nếu k không dương thì trả về danh sách rỗng.

    heap = []                                       # Khởi tạo Min-Heap để lưu các giao dịch có sai lệch lớn nhất.

    for index, transaction in enumerate(data):     # Duyệt từng giao dịch và lấy cả vị trí của giao dịch.

        value = transaction.get("absolute_difference") # Lấy giá trị sai lệch tuyệt đối của giao dịch.

        # Bỏ qua giao dịch chưa có đủ hai phía
        if value is None:                           # Kiểm tra giao dịch chưa có giá trị sai lệch xác định.
            continue                                # Bỏ qua giao dịch này và chuyển sang giao dịch tiếp theo.

        item = (value, -index, transaction)         # Tạo phần tử gồm sai lệch, vị trí đảo ngược và dữ liệu giao dịch.

        if len(heap) < k:                           # Nếu Heap chưa đủ k phần tử.
            heapq.heappush(heap, item)              # Thêm giao dịch mới vào Min-Heap.

        elif item[:2] > heap[0][:2]:                # Nếu giao dịch mới có sai lệch lớn hơn phần tử nhỏ nhất trong Heap.
            heapq.heapreplace(heap, item)           # Thay phần tử nhỏ nhất bằng giao dịch mới.

    # Sắp xếp Top-K theo thứ tự giảm dần
    result = sorted(                                # Sắp xếp các phần tử được chọn trong Heap.
        heap,                                       # Danh sách các phần tử đang có trong Heap.
        key=lambda x: (-x[0], -x[1])                # Sắp xếp sai lệch giảm dần; nếu bằng nhau thì giữ thứ tự ban đầu.
    )

    return [item[2] for item in result]             # Chỉ trả về dữ liệu giao dịch, không trả về giá trị phụ trong Heap.

# Xác định FIELDS_TO_COMPARE phục vụ bước xử lý tiếp theo.
FIELDS_TO_COMPARE = ("transaction_id", "account_id", "amount", "transaction_date", "transaction_time", "status")

def exact_nested_loop(bank_valid, enterprise_valid):
    """Đối soát cấp 1 bằng vòng lặp lồng nhau, không dùng Dictionary/Set để ghép mã."""
    # Gán (matched, mismatched, bank_only, enterprise_only) từ ([], [], [], []).
    matched, mismatched, bank_only, enterprise_only = [], [], [], []
    for bank_row in bank_valid:  # Với mỗi dòng ngân hàng, quét tuần tự phía doanh nghiệp.
        # Xác định enterprise_row phục vụ bước xử lý tiếp theo.
        enterprise_row = None
        for candidate in enterprise_valid:  # Đây là vòng quét đối chứng O(n*m).
            # Kiểm tra điều kiện candidate['transaction_id'] == bank_row['transaction_id'].
            if candidate["transaction_id"] == bank_row["transaction_id"]:
                # Xác định enterprise_row phục vụ bước xử lý tiếp theo.
                enterprise_row = candidate
                # Thoát vòng lặp.
                break
        if enterprise_row is None:  # Không tìm thấy cùng mã ở nguồn doanh nghiệp.
            # Thực hiện bank_only.append.
            bank_only.append(bank_row)
            # Chuyển sang lượt duyệt tiếp theo.
            continue
        # Xác định is_exact phục vụ bước xử lý tiếp theo.
        is_exact = all(bank_row[field] == enterprise_row[field] for field in FIELDS_TO_COMPARE[1:])
        # Xác định pair phục vụ bước xử lý tiếp theo.
        pair = {"bank": bank_row, "enterprise": enterprise_row}
        if is_exact:  # So sánh các trường còn lại sau khi mã đã khớp.
            # Thực hiện matched.append.
            matched.append(pair)
        else:
            # Thực hiện mismatched.append.
            mismatched.append(pair)
    for enterprise_row in enterprise_valid:  # Tìm các giao dịch chỉ có ở phía doanh nghiệp.
        # Xác định danh sách kết quả phù hợp.
        found = False
        # Duyệt bank_valid theo từng bank_row.
        for bank_row in bank_valid:
            # Kiểm tra điều kiện bank_row['transaction_id'] == enterprise_row['transaction_id'].
            if bank_row["transaction_id"] == enterprise_row["transaction_id"]:
                # Xác định danh sách kết quả phù hợp.
                found = True
                # Thoát vòng lặp.
                break
        # Kiểm tra điều kiện not found.
        if not found:
            # Thực hiện enterprise_only.append.
            enterprise_only.append(enterprise_row)
    # Xác định common_count phục vụ bước xử lý tiếp theo.
    common_count = len(matched) + len(mismatched)
    # Trả kết quả cho nơi gọi hàm.
    return {
        "matched": matched,
        "mismatched": mismatched,
        "bank_only": bank_only,
        "enterprise_only": enterprise_only,
        "set_stats": {
            "common": common_count,
            "matched": len(matched),
            "mismatched": len(mismatched),
            "only_bank": len(bank_only),
            "only_enterprise": len(enterprise_only),
        },
    }

def canonical_result(result):
    """Chuẩn hóa thứ tự đầu ra để so sánh logic, không phụ thuộc thứ tự duyệt Set."""
    # Xác định paired phục vụ bước xử lý tiếp theo.
    paired = {}
    # Duyệt ('matched', 'mismatched') theo từng key.
    for key in ("matched", "mismatched"):
        # Gán paired[key] từ sorted(((row['bank']['transaction_id'], row['enterprise']['transaction_id'], tuple((row['bank'].get(.
        paired[key] = sorted(
            (row["bank"]["transaction_id"], row["enterprise"]["transaction_id"],
             tuple(row["bank"].get(f) for f in FIELDS_TO_COMPARE),
             tuple(row["enterprise"].get(f) for f in FIELDS_TO_COMPARE))
            for row in result[key]
        )
    # Xác định bank_only phục vụ bước xử lý tiếp theo.
    bank_only = sorted((row["transaction_id"], tuple(row.get(f) for f in FIELDS_TO_COMPARE)) for row in result["bank_only"])
    # Xác định enterprise_only phục vụ bước xử lý tiếp theo.
    enterprise_only = sorted((row["transaction_id"], tuple(row.get(f) for f in FIELDS_TO_COMPARE)) for row in result["enterprise_only"])
    # Trả kết quả cho nơi gọi hàm.
    return paired, bank_only, enterprise_only, result["set_stats"]



# ==============================================
# MODULE 6 — TÍCH HỢP VÀ GIAO DIỆN
# Người phụ trách: khâu tích hợp
#
# AI hỗ trợ: ChatGPT (OpenAI).
# Phạm vi: thiết kế pipeline, xây dựng CLI,
# tra cứu, lọc, xuất CSV và hiệu chỉnh mã nguồn.
# khâu tích hợp chịu trách nhiệm kiểm tra, đọc hiểu
# và giải thích mã nguồn trước khi bàn giao.
# ==============================================
# khâu tích hợp: adapter giao diện nối các hàm thật của khâu tiền xử lý và đối soát chính xác, khâu đối soát nâng cao và khâu phân tích tài chính.
import csv  # Đọc/ghi CSV.
from pathlib import Path  # Tạo và kiểm tra đường dẫn dữ liệu.
from pprint import pprint  # In kết quả dạng dễ đọc trong CLI.

# Danh sách cột chuẩn của kết quả phẳng, thống nhất với schema đầu ra khâu đối soát nâng cao.
RESULT_FIELDS = [
    "bank_id", "enterprise_id", "bank_amount", "enterprise_amount",
    "amount_difference", "absolute_difference", "time_difference",
    "result_status", "reason", "similarity_score", "candidates", "source",
]


def search_transaction(rows, transaction_id):
    """Tìm kiếm tuyến tính theo mã giao dịch."""

    # Chuẩn hóa mã người dùng nhập.
    wanted = str(transaction_id or "").strip().upper()

    # Không tìm kiếm nếu mã rỗng.
    if not wanted:
        # Trả kết quả cho nơi gọi hàm.
        return []

    # Duyệt tất cả kết quả đối soát.
    return [
        row for row in rows
        if wanted in {
            str(row.get("bank_id") or "").strip().upper(),
            str(row.get("enterprise_id") or "").strip().upper()
        }
    ]

def filter_by_status(rows, status):
    """Lọc kết quả theo trạng thái đối soát."""

    # Chuẩn hóa trạng thái cần tìm.
    wanted = str(status or "").strip().upper()

    # Trả danh sách rỗng nếu chưa nhập trạng thái.
    if not wanted:
        # Trả kết quả cho nơi gọi hàm.
        return []

    # Chỉ giữ những dòng có trạng thái phù hợp.
    return [
        row for row in rows
        if row.get("result_status") == wanted
    ]

def export_csv(rows, filepath):
    """Ghi các dòng kết quả phẳng vào CSV UTF-8-SIG và trả về đường dẫn."""
    path = Path(filepath)  # Chuẩn hóa đầu vào thành Path.
    path.parent.mkdir(parents=True, exist_ok=True)  # Tạo thư mục nếu chưa có.
    # Quản lý tài nguyên và tự đóng khi kết thúc.
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        # Xác định writer phục vụ bước xử lý tiếp theo.
        writer = csv.DictWriter(file, fieldnames=RESULT_FIELDS, extrasaction="ignore")
        writer.writeheader()  # Ghi tiêu đề cột kể cả khi danh sách rỗng.
        writer.writerows(rows)  # Ghi từng dòng phẳng.
    # Trả kết quả cho nơi gọi hàm.
    return path


def _quality_rows(prep, source_name):
    """Chuyển dữ liệu lỗi khâu tiền xử lý và đối soát chính xác thành dòng báo cáo."""

    # Xác định rows phục vụ bước xử lý tiếp theo.
    rows = []

    # Duyệt hai nhóm dữ liệu bị cách ly.
    for bucket, status in (
        ("duplicates", "DUPLICATE"),
        ("invalids", "INVALID")
    ):

        # Duyệt prep.get(bucket, []) theo từng record.
        for record in prep.get(bucket, []):

            # Xác định nguồn giao dịch.
            is_bank = source_name == "BANK"

            # Lấy dữ liệu nằm trong Dictionary lồng.
            original = (
                record.get("record")
                or record.get("raw_row")
                or {}
            )

            # Xác định mã giao dịch duy nhất.
            tx_id = record.get("transaction_id")
            # Xác định số tiền giao dịch mô phỏng.
            amount = original.get("amount")

            # Chuẩn hóa thành schema báo cáo.
            rows.append({
                "bank_id": tx_id if is_bank else None,

                "enterprise_id": (
                    None if is_bank else tx_id
                ),

                "bank_amount": (
                    amount if is_bank else None
                ),

                "enterprise_amount": (
                    None if is_bank else amount
                ),

                "amount_difference": None,
                "absolute_difference": None,
                "time_difference": None,
                "result_status": status,

                # Giữ nguyên lý do lỗi do khâu tiền xử lý và đối soát chính xác phát hiện.
                "reason": record.get("reason", ""),

                "similarity_score": None,
                "candidates": None,
                "source": source_name
            })

    # Trả kết quả cho nơi gọi hàm.
    return rows


def extract_discrepancies(flat_results):
    """Lấy các cặp đã đối chiếu có sai lệch số để khâu phân tích tài chính sắp xếp/ưu tiên."""
    # Trả kết quả cho nơi gọi hàm.
    return [
        row for row in flat_results
        if row.get("result_status") in {"WITHIN_TOLERANCE", "DISCREPANCY"}
        and row.get("absolute_difference") is not None
    ]


def run_pipeline_from_rows(bank_rows, enterprise_rows):
    """Chạy pipeline nghiệp vụ trên hai danh sách dòng CSV đã đọc."""
    bank_prep = preprocess_data(bank_rows, "BANK")  # khâu tiền xử lý và đối soát chính xác chuẩn hóa và tách dòng lỗi.
    # Xác định enterprise_prep phục vụ bước xử lý tiếp theo.
    enterprise_prep = preprocess_data(enterprise_rows, "ENTERPRISE")
    exact = exact_matching(bank_prep["valid"], enterprise_prep["valid"])  # khâu tiền xử lý và đối soát chính xác đối soát cấp 1.
    advanced = advanced_match(exact)  # khâu đối soát nâng cao xử lý ngưỡng và đề xuất ứng viên khác mã.
    flat_results = combine_results(exact, advanced)  # khâu đối soát nâng cao tạo schema phẳng cho khâu phân tích tài chính/khâu tích hợp.
    stats = financial_summary(bank_prep["valid"], enterprise_prep["valid"], exact, advanced)  # khâu phân tích tài chính thống kê.
    discrepancies = extract_discrepancies(flat_results)  # Adapter khâu tích hợp lấy các sai lệch có cặp.
    sorted_discrepancies = merge_sort(discrepancies)  # khâu phân tích tài chính sắp xếp bằng Merge Sort.
    top_k = get_top_k(discrepancies, 5)  # khâu phân tích tài chính lấy tối đa 5 sai lệch lớn nhất bằng Heap.
    # Xác định quality_rows phục vụ bước xử lý tiếp theo.
    quality_rows = _quality_rows(bank_prep, "BANK") + _quality_rows(enterprise_prep, "ENTERPRISE")
    # Xác định export_rows phục vụ bước xử lý tiếp theo.
    export_rows = [dict(row, source="MATCHING") for row in flat_results] + quality_rows
    # Trả kết quả cho nơi gọi hàm.
    return {
        "bank": bank_prep,
        "enterprise": enterprise_prep,
        "exact": exact,
        "advanced": advanced,
        "results": export_rows,
        "discrepancies": sorted_discrepancies,
        "top_k": top_k,
        "statistics": stats,
    }


def run_pipeline(bank_csv, enterprise_csv):
    """Đọc hai tệp bằng hàm load_csv của khâu tiền xử lý và đối soát chính xác rồi gọi pipeline chung."""
    bank_rows = load_csv(str(bank_csv))  # Dùng hàm đọc CSV của khâu tiền xử lý và đối soát chính xác, không gọi tt.read_csv.
    # Xác định danh sách giao dịch doanh nghiệp.
    enterprise_rows = load_csv(str(enterprise_csv))
    # Trả kết quả cho nơi gọi hàm.
    return run_pipeline_from_rows(bank_rows, enterprise_rows)


def cli():
    """Giao diện dòng lệnh của ReconcilePro."""

    # Hiển thị thông tin để theo dõi kết quả xử lý.
    print("===== RECONCILEPRO =====")

    # Chọn quy mô dữ liệu.
    size = input(
        "Chọn bộ dữ liệu (100/1000/10000): "
    ).strip()

    # Kiểm tra lựa chọn.
    if size not in {str(n) for n in DATA_SIZES}:
        # Hiển thị thông tin để theo dõi kết quả xử lý.
        print("Quy mô không hợp lệ.")
        # Trả kết quả cho nơi gọi hàm.
        return

    # Xác định thư mục chứa CSV.
    folder = DATA_DIR / f"size_{size}"

    try:
        # Chạy toàn bộ chương trình đối soát.
        pipeline = run_pipeline(
            folder / "bank.csv",
            folder / "enterprise.csv"
        )

    except (OSError, ValueError, KeyError) as exc:
        # Hiển thị thông tin để theo dõi kết quả xử lý.
        print("Không thể chạy đối soát:", exc)
        # Trả kết quả cho nơi gọi hàm.
        return

    # Hiển thị thông tin để theo dõi kết quả xử lý.
    print("Đối soát hoàn tất.")

    # Lặp menu cho đến khi người dùng chọn thoát.
    while True:

        # Hiển thị thông tin để theo dõi kết quả xử lý.
        print("\n===== MENU CHỨC NĂNG =====")
        # Hiển thị thông tin để theo dõi kết quả xử lý.
        print("1. Xem thống kê tài chính")
        # Hiển thị thông tin để theo dõi kết quả xử lý.
        print("2. Xem Top 5 giao dịch sai lệch")
        # Hiển thị thông tin để theo dõi kết quả xử lý.
        print("3. Tra cứu mã giao dịch")
        # Hiển thị thông tin để theo dõi kết quả xử lý.
        print("4. Xuất báo cáo CSV")
        # Hiển thị thông tin để theo dõi kết quả xử lý.
        print("5. Lọc theo trạng thái")
        # Hiển thị thông tin để theo dõi kết quả xử lý.
        print("6. Xem kết quả đối soát")
        # Hiển thị thông tin để theo dõi kết quả xử lý.
        print("0. Thoát")

        # Xác định lựa chọn chức năng từ người dùng.
        choice = input("Chọn chức năng: ").strip()

        # Kiểm tra điều kiện choice == '1'.
        if choice == "1":

            # Hiển thị cấu trúc kết quả dễ đọc.
            pprint(pipeline["statistics"])

        # Kiểm tra điều kiện choice == '2'.
        elif choice == "2":

            # Hiển thị cấu trúc kết quả dễ đọc.
            pprint(pipeline["top_k"])

        # Kiểm tra điều kiện choice == '3'.
        elif choice == "3":

            # Xác định key phục vụ bước xử lý tiếp theo.
            key = input("Nhập mã giao dịch: ")

            # Xác định danh sách kết quả phù hợp.
            found = search_transaction(
                pipeline["results"], key
            )

            # Hiển thị thông tin để theo dõi kết quả xử lý.
            print("Số kết quả:", len(found))
            # Hiển thị cấu trúc kết quả dễ đọc.
            pprint(found)

        # Kiểm tra điều kiện choice == '4'.
        elif choice == "4":

            # Xác định đường dẫn tệp kết quả.
            path = (
                RESULT_DIR
                / f"bao_cao_size_{size}.csv"
            )

            try:
                # Xác định output phục vụ bước xử lý tiếp theo.
                output = export_csv(
                    pipeline["results"], path
                )
                # Hiển thị thông tin để theo dõi kết quả xử lý.
                print("Đã xuất:", output)

            except OSError as exc:
                # Hiển thị thông tin để theo dõi kết quả xử lý.
                print("Không thể xuất báo cáo:", exc)

        # Kiểm tra điều kiện choice == '5'.
        elif choice == "5":

            # Xác định trạng thái giao dịch.
            status = input("Nhập trạng thái: ")

            # Xác định danh sách kết quả phù hợp.
            found = filter_by_status(
                pipeline["results"], status
            )

            # Hiển thị thông tin để theo dõi kết quả xử lý.
            print("Số kết quả:", len(found))
            # Hiển thị cấu trúc kết quả dễ đọc.
            pprint(found[:20])

        # Kiểm tra điều kiện choice == '6'.
        elif choice == "6":

            # Hiển thị thông tin để theo dõi kết quả xử lý.
            print(
                "Tổng số dòng:",
                len(pipeline["results"])
            )

            # Chỉ hiển thị 20 dòng để tránh quá dài.
            pprint(pipeline["results"][:20])

        # Kiểm tra điều kiện choice == '0'.
        elif choice == "0":

            # Hiển thị thông tin để theo dõi kết quả xử lý.
            print("Đã kết thúc chương trình.")
            # Thoát vòng lặp.
            break

        else:

            # Hiển thị thông tin để theo dõi kết quả xử lý.
            print("Lựa chọn không hợp lệ.")
