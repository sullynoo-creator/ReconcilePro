"""thuat_toan.py — TẦNG GIẢI THUẬT (mẫu chuẩn Project cuối kỳ CTDL&GT – HUB).

Quy tắc: mọi cấu trúc dữ liệu và giải thuật nằm ở file này; app.py (Streamlit) chỉ
gọi hàm và hiển thị kết quả. Notebook Colab import lại đúng file này để báo cáo,
kiểm thử và đo hiệu năng trên cùng một mã nguồn.

Dữ liệu chỉ là MÔ PHỎNG — không dùng thông tin thật của khách hàng.
"""
from __future__ import annotations
import csv  # Đọc/ghi CSV.
import heapq  # Min-Heap cho Top-K.
from pathlib import Path  # Quản lý đường dẫn.
from pprint import pprint  # In kết quả CLI.
import os  # Tạo thư mục khi lưu dữ liệu.
import random  # Sinh dữ liệu mô phỏng có seed.
from datetime import datetime, timedelta  # Xử lý ngày giờ.

# Thư mục chứa dữ liệu chính.
DATA_SIZES = (100, 1000, 10000)  # Ba quy mô chính.
DATA_DIR = Path("data")
# Thư mục lưu báo cáo và kiểm thử.
RESULT_DIR = Path("results")

# Sáu trường chuẩn của CSV đầu vào.
FIELDS = [
    "transaction_id",
    "account_id",
    "amount",
    "transaction_date",
    "transaction_time",
    "status"
]

# Ba trạng thái nghiệp vụ hợp lệ.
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

    if n <= 0:
        return bank_rows, enterprise_rows, expected_results

    # Mốc đầu của khoảng ngày mô phỏng.
    base_date = datetime(2026, 11, 28, 8, 0, 0)
    # Danh sách tài khoản mô phỏng, tăng theo quy mô.
    accounts = [f"TK{i:03d}" for i in range(1, max(10, n // 5) + 1)]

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

        # Tạo bản ghi gốc ngân hàng theo schema thống nhất.
        bank_record = {
            "transaction_id": tx_id,
            "account_id": acc_id,
            "amount": amount,
            "transaction_date": tx_date,
            "transaction_time": tx_time,
            "status": status,
        }

        # Rút số ngẫu nhiên để chọn nhóm tình huống.
        r = i % 20 if n <= 20 else rng.random()

        if (n <= 20 and i in (13, 14)) or (n > 20 and 0.65 <= r < 0.73):
            bank_rows.append(bank_record)
            ent_record = bank_record.copy()
            if i % 2 == 0:
                ent_record["amount"] = max(1000, amount + rng.choice([-1000, -500, 500, 1000]))
                note = "Lệch tiền trong ngưỡng (<= 1.000đ)"
            else:
                new_dt = dt + timedelta(minutes=rng.choice([-3, 2, 5]))
                ent_record["transaction_date"] = new_dt.strftime("%Y-%m-%d")
                ent_record["transaction_time"] = new_dt.strftime("%H:%M:%S")
                note = "Lệch thời gian trong ngưỡng (<= 5 phút)"
            enterprise_rows.append(ent_record)
            expected_results.append({
                "bank_id": tx_id,
                "enterprise_id": tx_id,
                "expected_status": "WITHIN_TOLERANCE",
                "note": note,
            })

        elif (n <= 20 and i in (15, 16)) or (n > 20 and 0.73 <= r < 0.81):
            bank_rows.append(bank_record)
            ent_record = bank_record.copy()
            kind = i % 3
            if kind == 0:
                ent_record["amount"] = amount + rng.choice([5000, 10000, 50000])
                note = "Lệch số tiền vượt ngưỡng (> 1.000đ)"
            elif kind == 1:
                new_dt = dt + timedelta(minutes=rng.randint(15, 120))
                ent_record["transaction_date"] = new_dt.strftime("%Y-%m-%d")
                ent_record["transaction_time"] = new_dt.strftime("%H:%M:%S")
                note = "Lệch thời gian vượt ngưỡng (> 5 phút)"
            else:
                other_statuses = [s for s in VALID_STATUSES if s != status]
                ent_record["status"] = rng.choice(other_statuses)
                note = f"Lệch trạng thái ({status} vs {ent_record['status']})"
            enterprise_rows.append(ent_record)
            expected_results.append({
                "bank_id": tx_id,
                "enterprise_id": tx_id,
                "expected_status": "DISCREPANCY",
                "note": note,
            })

        elif (n <= 20 and i == 17) or (n > 20 and 0.81 <= r < 0.87):
            bank_rows.append(bank_record)
            expected_results.append({
                "bank_id": tx_id,
                "enterprise_id": "",
                "expected_status": "ONLY_BANK",
                "note": "Chỉ tồn tại ở nguồn ngân hàng",
            })

        elif (n <= 20 and i == 18) or (n > 20 and 0.87 <= r < 0.93):
            ent_record = bank_record.copy()
            ent_record["transaction_id"] = f"DN{i:05d}"
            enterprise_rows.append(ent_record)
            expected_results.append({
                "bank_id": "",
                "enterprise_id": ent_record["transaction_id"],
                "expected_status": "ONLY_ENTERPRISE",
                "note": "Chỉ tồn tại ở nguồn doanh nghiệp",
            })

        elif (n <= 20 and i in (19, 20)) or (n > 20 and r >= 0.93):
            bank_rows.append(bank_record)
            ent_record = bank_record.copy()
            ent_record["transaction_id"] = f"DN{i:05d}"
            new_dt = dt + timedelta(minutes=rng.randint(1, 3))
            ent_record["transaction_date"] = new_dt.strftime("%Y-%m-%d")
            ent_record["transaction_time"] = new_dt.strftime("%H:%M:%S")
            enterprise_rows.append(ent_record)
            expected_results.append({
                "bank_id": tx_id,
                "enterprise_id": ent_record["transaction_id"],
                "expected_status": "REVIEW_REQUIRED",
                "note": "Khác mã nhưng cùng tài khoản, số tiền, trạng thái và gần giờ",
            })

        else:
            bank_rows.append(bank_record)
            enterprise_rows.append(bank_record.copy())
            expected_results.append({
                "bank_id": tx_id,
                "enterprise_id": tx_id,
                "expected_status": "MATCHED",
                "note": "Khớp hoàn toàn 6 trường",
            })

    if include_errors:
        # 1. Ca nhiều ứng viên tương đồng (REVIEW_REQUIRED - không tự ghép)
        multi_dt = base_date + timedelta(days=1, hours=2)
        multi_bank = {
            "transaction_id": f"GD{n + 1:05d}",
            "account_id": "TK999",
            "amount": 750000,
            "transaction_date": multi_dt.strftime("%Y-%m-%d"),
            "transaction_time": multi_dt.strftime("%H:%M:%S"),
            "status": "SUCCESS",
        }
        bank_rows.append(multi_bank)
        for k in (1, 2):
            dt_cand = multi_dt + timedelta(minutes=k)
            enterprise_rows.append({
                "transaction_id": f"DN{n + k:05d}",
                "account_id": "TK999",
                "amount": 750000,
                "transaction_date": dt_cand.strftime("%Y-%m-%d"),
                "transaction_time": dt_cand.strftime("%H:%M:%S"),
                "status": "SUCCESS",
            })
        expected_results.append({
            "bank_id": multi_bank["transaction_id"],
            "enterprise_id": f"DN{n+1:05d} | DN{n+2:05d}",
            "expected_status": "REVIEW_REQUIRED",
            "note": "Nhiều ứng viên tương đồng (cần xác minh, không tự ghép)",
        })

        # 2. Tạo nhóm trùng mã riêng GD_DUP_01 (không ảnh hưởng giao dịch gốc GD00001)
        if bank_rows:
            dup = bank_rows[0].copy()
            dup["transaction_id"] = "GD_DUP_01"
            bank_rows.append(dup)
            dup2 = dup.copy()
            dup2["amount"] += 10000
            bank_rows.append(dup2)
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
        for inv, source, err_note in invalid_cases:
            if source == "BANK":
                bank_rows.append(inv)
                expected_results.append({
                    "bank_id": inv["transaction_id"],
                    "enterprise_id": "",
                    "expected_status": "INVALID",
                    "note": err_note,
                })
            else:
                enterprise_rows.append(inv)
                expected_results.append({
                    "bank_id": "",
                    "enterprise_id": inv["transaction_id"],
                    "expected_status": "INVALID",
                    "note": err_note,
                })

    rng.shuffle(bank_rows)
    rng.shuffle(enterprise_rows)
    return bank_rows, enterprise_rows, expected_results


def save_csv(rows: list[dict], filepath: str, fieldnames: list[str] | None = None):
    """Xuất danh sách dict ra tập tin CSV chuẩn UTF-8-SIG."""
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    if fieldnames is None:
        fieldnames = FIELDS  # Sử dụng đúng chuẩn sáu trường giao dịch.
    # Quản lý tài nguyên và tự đóng khi kết thúc.
    with open(filepath, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

# ==============================================================================
# MODULE 2: TIỀN XỬ LÝ DỮ LIỆU & ĐỐI SOÁT CHÍNH XÁC
# Tổng quan luồng xử lý của Module 2:
#   Bước 1: Đọc file CSV đầu vào thành danh sách các từ điển (load_csv)
#   Bước 2: Tiền xử lý 2 lượt (preprocess_data) -> chuẩn hóa dữ liệu, tách dòng lỗi (INVALID) và cách ly dòng trùng mã (DUPLICATE)
#   Bước 3: Lập bảng chỉ mục Dictionary (build_index) -> tra cứu giao dịch theo mã trong O(1) trung bình
#   Bước 4: Đối soát cấp độ 1 (exact_matching) -> dùng phép giao (&) và phép hiệu (-) của Set để phân loại trong O(n + m)
# ==============================================================================


# ------------------------------------------------------------------------------
# HÀM PHỤ 1: Làm sạch chuỗi ký tự, tránh lỗi biến None thành chữ "NONE"
# ------------------------------------------------------------------------------
def _lay_chuoi_sach(gia_tri):
    """Chuẩn hóa chuỗi và giữ giá trị thiếu dưới dạng chuỗi rỗng."""
    # Kiểm tra trước xem ô dữ liệu có bị trống hoàn toàn (None) do thiếu cột trong file hay không
    # Nếu không có dòng if này, str(None) sẽ biến thành chuỗi "None" rồi .upper() thành "NONE" -> làm lọt dòng thiếu mã!
    if gia_tri is None:
        return ""  # Trả về chuỗi rỗng "" để các bước sau nhận diện đúng là bị thiếu dữ liệu
    # Ép gia_tri sang kiểu chuỗi (str), sau đó .strip() cắt bỏ toàn bộ khoảng trắng thừa ở đầu và cuối (VD: " gd001 " -> "gd001")
    return str(gia_tri).strip()


# ------------------------------------------------------------------------------
# HÀM PHỤ 2: Kiểm tra và chuyển số tiền thô sang số nguyên dương (int)
# Quy tắc: chỉ nhận số nguyên dương (> 0); nếu có dấu phẩy thì phải đúng chuẩn hàng nghìn (VD: "500,000"), loại "1,5", "-50000", "abc", "100²"
# ------------------------------------------------------------------------------
def _chuyen_so_tien_nguyen_duong(raw_amount):
    """Trả số tiền nguyên dương hoặc None nếu không hợp lệ."""
    # Loại ngay nếu thiếu dữ liệu (None) hoặc mang kiểu đúng/sai (bool: True/False)
    # Cần chặn riêng bool vì trong Python, True == 1 và False == 0 nên isinstance(True, int) trả về True; không chặn sẽ nhận nhầm True là 1 đồng
    if raw_amount is None or isinstance(raw_amount, bool):
        return None  # Trả về None để báo cho hàm preprocess_data biết ô số tiền này bị lỗi

    # Nếu đầu vào đã là số nguyên int sẵn (ví dụ đọc từ danh sách mẫu: 200000) thì kiểm tra luôn > 0
    if isinstance(raw_amount, int):
        # Toán tử điều kiện 1 dòng: nếu lớn hơn 0 thì giữ nguyên số tiền, ngược lại (<= 0 như 0 hay -50000) thì trả về None
        return raw_amount if raw_amount > 0 else None

    # Nếu không phải int sẵn (thường là chuỗi đọc từ file CSV), ép sang chuỗi và xóa khoảng trắng thừa hai đầu
    chuoi = str(raw_amount).strip()
    if chuoi == "":  # Nếu chuỗi rỗng (ô tiền bỏ trống) thì không thể chuyển thành số
        return None  # Trả về None báo lỗi số tiền

    # Trường hợp chuỗi có chứa dấu phẩy ",": kiểm tra xem có đúng định dạng phân cách hàng nghìn hay không (VD: "1,250,000")
    if "," in chuoi:
        nhom = chuoi.split(",")  # Cắt chuỗi tại mỗi dấu phẩy thành một list các nhóm nhỏ (VD: "500,000" -> ["500", "000"])

        # Kiểm tra nhóm đầu tiên nhom[0] (nhóm trước dấu phẩy đầu tiên):
        # - isascii() và isdigit(): bắt buộc chỉ gồm chữ số 0-9 chuẩn (chặn các ký tự mũ Unicode như "²")
        # - len(nhom[0]) phải từ 1 đến 3 chữ số (hợp lệ: "5", "50", "500"; sai: "", "1234")
        if not (nhom[0].isascii() and nhom[0].isdigit()) or len(nhom[0]) < 1 or len(nhom[0]) > 3:
            return None  # Nhóm đầu sai quy tắc hàng nghìn -> loại ngay

        # Duyệt qua từng nhóm đứng sau dấu phẩy đầu tiên (nhom[1:] là lát cắt list bỏ qua phần tử đầu tiên)
        for phan in nhom[1:]:
            # Mọi nhóm phía sau dấu phẩy bắt buộc phải có ĐÚNG 3 chữ số ASCII 0-9 (để loại trường hợp thập phân kiểu Việt Nam như "1,5")
            if not (phan.isascii() and phan.isdigit()) or len(phan) != 3:
                return None  # Sai độ dài 3 chữ số hoặc chứa ký tự lạ -> loại ngay

        # Khi mọi nhóm đều đạt chuẩn hàng nghìn, dùng "".join(nhom) ghép liền các nhóm lại thành 1 chuỗi không dấu phẩy ("500000")
        chuoi = "".join(nhom)

    # Kiểm tra lại toàn bộ chuỗi cuối cùng: chỉ cho phép chữ số ASCII 0-9 (tự động loại dấu trừ "-", dấu chấm ".", chữ "abc", ký tự mũ "²")
    if not (chuoi.isascii() and chuoi.isdigit()):
        return None  # Chứa ký tự không phải chữ số 0-9 -> không hợp lệ

    # Dùng khối try / except để ép kiểu sang số nguyên int an toàn, tránh trường hợp lỗi bất ngờ làm sập chương trình
    try:
        so_tien = int(chuoi)  # Chuyển chuỗi chữ số sạch (VD: "500000") thành kiểu số nguyên int (500000) để cộng trừ tính toán
    except ValueError:
        return None  # Nếu không thể ép sang int thì trả về None

    # Kiểm tra lần cuối: giao dịch hợp lệ phải có số tiền lớn hơn 0 (loại trường hợp "0" hoặc "000")
    return so_tien if so_tien > 0 else None


# ------------------------------------------------------------------------------
# HÀM 1: Đọc dữ liệu từ file CSV vào chương trình — Độ phức tạp O(n)
# ------------------------------------------------------------------------------
def load_csv(filepath):
    """Đọc CSV giao dịch đúng sáu cột; giữ giá trị thô để tiền xử lý."""
    rows = []  # Khởi tạo list rỗng để chứa từng bản ghi giao dịch (mỗi phần tử trong list sẽ là 1 dictionary)

    # Câu lệnh with open(...) giúp mở file và TỰ ĐỘNG đóng file sau khi đọc xong, tránh rò rỉ bộ nhớ
    # "r" là chế độ chỉ đọc (read); encoding="utf-8-sig" giúp đọc đúng tiếng Việt và tự bỏ ký tự ẩn BOM do Excel tạo ra
    with open(filepath, "r", encoding="utf-8-sig") as f:
        # csv.DictReader tự động lấy dòng đầu tiên của file CSV làm tên khóa (key) cho từng dòng dữ liệu phía dưới
        reader = csv.DictReader(f)
        # Từ chối tệp thiếu/thừa/trùng cột; thứ tự cột có thể khác.
        headers = reader.fieldnames or []
        if len(headers) != len(FIELDS) or set(headers) != set(FIELDS):
            raise ValueError("CSV đầu vào phải có đủ và đúng 6 cột giao dịch.")
        for row in reader:  # Duyệt tuần tự từ dòng đầu đến dòng cuối của file CSV — chạy n lần -> O(n)
            rows.append(dict(row))  # Ép mỗi dòng thành dict chuẩn của Python rồi thêm vào cuối danh sách rows
    return rows  # Trả về danh sách chứa toàn bộ bản ghi thô (list[dict])


# ------------------------------------------------------------------------------
# HÀM 2: Tiền xử lý dữ liệu theo cơ chế 2 LƯỢT — Độ phức tạp O(n) trung bình, bộ nhớ O(n)
#   - Lượt 1: Chuẩn hóa 6 trường, kiểm tra định dạng; dòng lỗi -> tách vào invalids; dòng sạch -> lưu tạm và đếm tần suất mã
#   - Lượt 2: Kiểm tra tần suất mã; mã nào xuất hiện > 1 lần -> cách ly TOÀN BỘ sang duplicates; mã duy nhất -> đưa vào valid
# ------------------------------------------------------------------------------
def preprocess_data(rows, source_name="UNKNOWN"):
    """Chuẩn hóa hai lượt: loại dòng lỗi trước, sau đó cách ly các dòng hợp lệ trùng mã."""
    tam_hop_le = []  # List tạm lưu các bản ghi đã sạch ở Lượt 1 (chưa lọc trùng mã)
    invalids = []  # List lưu riêng các bản ghi lỗi định dạng (nhãn INVALID) để báo cáo, không đưa vào đối soát
    dem_ma = {}  # Dictionary đếm số lần xuất hiện của từng mã giao dịch (khóa: transaction_id -> giá trị: số lần xuất hiện)

    # ===== LƯỢT 1: Chuẩn hóa dữ liệu, lọc dòng lỗi (INVALID) và đếm số lần xuất hiện của mỗi mã =====
    for row in rows:  # Duyệt lần lượt từng dòng bản ghi thô trong danh sách đầu vào — O(n)
        loi = []  # Tạo list rỗng chứa các lý do lỗi của riêng dòng hiện tại (1 dòng có thể mắc nhiều lỗi cùng lúc)

        # 1. Xử lý mã giao dịch (transaction_id): lấy giá trị theo khóa (dùng .get để không lỗi nếu thiếu cột), làm sạch và viết HOA
        tx_id = _lay_chuoi_sach(row.get("transaction_id")).upper()
        if tx_id == "":  # Nếu mã giao dịch bị rỗng hoặc thiếu
            loi.append("Thiếu mã giao dịch")  # Thêm thông báo lỗi vào danh sách loi

        # 2. Xử lý mã tài khoản (account_id): tương tự mã giao dịch, cắt khoảng trắng và đổi sang chữ IN HOA
        acc_id = _lay_chuoi_sach(row.get("account_id")).upper()
        if acc_id == "":  # Nếu thiếu mã tài khoản
            loi.append("Thiếu mã tài khoản")  # Thêm thông báo lỗi vào danh sách loi

        # 3. Xử lý số tiền (amount): gọi hàm phụ để kiểm tra và chuyển sang số nguyên dương int
        amount = _chuyen_so_tien_nguyen_duong(row.get("amount"))
        if amount is None:  # Nếu hàm phụ trả về None nghĩa là số tiền sai định dạng, âm, bằng 0 hoặc chứa chữ
            loi.append("Số tiền không hợp lệ")  # Ghi nhận lỗi số tiền

        # 4. Xử lý ngày (transaction_date) và giờ (transaction_time): cắt khoảng trắng thừa hai đầu trước khi kiểm tra khuôn
        tx_date = _lay_chuoi_sach(row.get("transaction_date"))
        tx_time = _lay_chuoi_sach(row.get("transaction_time"))

        # Kiểm tra khuôn NGÀY chuẩn YYYY-MM-DD (VD: "2026-11-28"):
        # - Phải dài đúng 10 ký tự; vị trí chỉ số 4 và 7 (đếm từ 0) phải là dấu gạch ngang "-"
        # - Cắt lấy 3 cụm năm ([:4]), tháng ([5:7]), ngày ([8:]) ghép lại: tất cả phải là chữ số ASCII 0-9
        dung_khuon_ngay = (
            len(tx_date) == 10
            and tx_date[4] == "-" and tx_date[7] == "-"
            and (tx_date[:4] + tx_date[5:7] + tx_date[8:]).isascii()
            and (tx_date[:4] + tx_date[5:7] + tx_date[8:]).isdigit()
        )

        # Kiểm tra khuôn GIỜ chuẩn HH:MM:SS (VD: "09:05:00"):
        # - Phải dài đúng 8 ký tự (loại giờ 1 chữ số như "9:05:00"); vị trí chỉ số 2 và 5 phải là dấu hai chấm ":"
        # - Cắt lấy 3 cụm giờ ([:2]), phút ([3:5]), giây ([6:]) ghép lại: tất cả phải là chữ số ASCII 0-9
        dung_khuon_gio = (
            len(tx_time) == 8
            and tx_time[2] == ":" and tx_time[5] == ":"
            and (tx_time[:2] + tx_time[3:5] + tx_time[6:]).isascii()
            and (tx_time[:2] + tx_time[3:5] + tx_time[6:]).isdigit()
        )

        # Phân tách rõ 2 loại lỗi ngày/giờ để thông báo cụ thể cho người dùng:
        if not dung_khuon_ngay or not dung_khuon_gio:  # Nếu sai cấu trúc ký tự (VD: "05/12/2026" hoặc "9:05:00")
            loi.append("Ngày/giờ sai định dạng YYYY-MM-DD HH:MM:SS")  # Ghi rõ lỗi sai khuôn định dạng
        else:  # Nếu đã đúng khuôn ký tự, dùng datetime.strptime kiểm tra ngày/giờ có tồn tại thực tế trên lịch không
            try:
                # Ghép ngày + dấu cách + giờ rồi ép sang kiểu datetime; nếu là ngày ảo (VD: "2026-02-30" hay tháng 13) Python sẽ báo ValueError
                datetime.strptime(tx_date + " " + tx_time, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                loi.append("Ngày hoặc giờ không tồn tại")  # Bắt lỗi ValueError và ghi nhận đúng nguyên nhân ngày/giờ không tồn tại

        # 5. Xử lý trạng thái giao dịch (status): làm sạch chuỗi, viết hoa rồi kiểm tra xem có nằm trong bộ 3 trạng thái hợp lệ không
        status = _lay_chuoi_sach(row.get("status")).upper()
        if status not in VALID_STATUSES:  # Toán tử "not in" kiểm tra status có khác ("SUCCESS", "FAILED", "PENDING") hay không
            loi.append("Trạng thái không hợp lệ")  # Nếu là trạng thái lạ (VD: "UNKNOWN") thì ghi nhận lỗi

        # Kiểm tra tổng hợp: nếu danh sách loi có ít nhất 1 phần tử (len(loi) > 0) nghĩa là dòng này bị lỗi
        if len(loi) > 0:
            invalids.append({  # Đóng gói thành 1 dict lưu thông tin truy vết rồi thêm vào danh sách invalids
                "source": source_name,  # Ghi rõ dòng lỗi đến từ nguồn nào (BANK hoặc ENTERPRISE)
                "transaction_id": tx_id if tx_id != "" else None,  # Lưu mã giao dịch nếu có; nếu thiếu mã thì để None
                "result_status": "INVALID",  # Gắn nhãn trạng thái là INVALID theo quy chuẩn nhóm
                "reason": "; ".join(loi),  # Dùng "; ".join() nối tất cả lý do trong list loi thành 1 chuỗi dễ đọc
                "raw_row": dict(row),  # Lưu bản sao dữ liệu gốc ban đầu để kế toán có thể đối chiếu lại
            })
            # Câu lệnh continue bỏ qua các dòng code bên dưới của vòng lặp hiện tại để nhảy sang dòng tiếp theo ngay lập tức
            # Nhờ vậy dòng lỗi KHÔNG bị đưa vào tam_hop_le và KHÔNG làm sai lệch bộ đếm dem_ma
            continue

        # Nếu vượt qua hết các bước kiểm tra trên, tạo một dict bản ghi sạch MỚI với đủ 6 trường chuẩn
        # Tạo dict mới giúp không làm thay đổi (mutate) dữ liệu gốc truyền vào hàm
        ban_ghi_sach = {
            "transaction_id": tx_id,  # Mã giao dịch đã chuẩn hóa (viết hoa, không khoảng trắng thừa)
            "account_id": acc_id,  # Mã tài khoản đã chuẩn hóa
            "amount": amount,  # Số tiền đã chuyển thành số nguyên dương int
            "transaction_date": tx_date,  # Ngày giao dịch đúng chuẩn YYYY-MM-DD
            "transaction_time": tx_time,  # Giờ giao dịch đúng chuẩn HH:MM:SS
            "status": status,  # Trạng thái giao dịch đúng chuẩn IN HOA
        }
        tam_hop_le.append(ban_ghi_sach)  # Lưu tạm bản ghi sạch vào list để chờ kiểm tra trùng mã ở Lượt 2

        # Cập nhật bộ đếm tần suất trong Dictionary dem_ma (tra cứu và gán đều tốn O(1) trung bình)
        if tx_id in dem_ma:  # Nếu mã giao dịch này đã xuất hiện trước đó trong cùng nguồn
            dem_ma[tx_id] = dem_ma[tx_id] + 1  # Cộng thêm 1 vào số lần xuất hiện
        else:  # Nếu đây là lần đầu tiên gặp mã này
            dem_ma[tx_id] = 1  # Gán số lần xuất hiện ban đầu là 1

    # ===== LƯỢT 2: Cách ly toàn bộ bản ghi trùng mã (DUPLICATE) để không bị ghi đè khi lập chỉ mục =====
    valid = []  # Danh sách chính thức chứa các giao dịch hợp lệ và có mã duy nhất (bàn giao cho bước đối soát)
    duplicates = []  # Danh sách cách ly các dòng trùng mã (cách ly CẢ 2 dòng thay vì giữ 1 xóa 1 để tránh sai số liệu tài chính)

    for rec in tam_hop_le:  # Duyệt lại từng bản ghi sạch đã gom ở Lượt 1 — O(n)
        tx_id = rec["transaction_id"]  # Lấy mã giao dịch của bản ghi đang xét
        if dem_ma[tx_id] > 1:  # Tra cứu nhanh O(1) trong dem_ma: nếu mã này xuất hiện từ 2 lần trở lên trong cùng nguồn
            duplicates.append({  # Đóng gói bản ghi bị trùng và đưa vào danh sách cách ly duplicates
                "source": source_name,  # Nguồn phát sinh trùng mã (BANK hoặc ENTERPRISE)
                "transaction_id": tx_id,  # Mã giao dịch bị trùng
                "result_status": "DUPLICATE",  # Gắn nhãn trạng thái là DUPLICATE
                "reason": "Trùng mã giao dịch trong cùng nguồn",  # Ghi rõ nguyên nhân cách ly
                "record": rec,  # Lưu kèm toàn bộ nội dung bản ghi sạch để phục vụ kiểm tra thủ công
            })
        else:  # Nếu dem_ma[tx_id] == 1 (mã giao dịch là duy nhất trong nguồn)
            valid.append(rec)  # Đưa bản ghi vào danh sách hợp lệ valid

    # Trả về một Dictionary lớn gom đủ 3 nhóm dữ liệu đầu ra và bảng thống kê số lượng (summary)
    return {
        "valid": valid,  # Các giao dịch sạch, duy nhất -> dùng làm đầu vào cho hàm exact_matching()
        "duplicates": duplicates,  # Các giao dịch bị cách ly do trùng mã trong cùng nguồn
        "invalids": invalids,  # Các giao dịch bị loại do thiếu hoặc sai định dạng
        "summary": {  # Bảng thống kê nhanh số lượng bản ghi ở từng nhóm
            "source": source_name,  # Tên nguồn dữ liệu vừa tiền xử lý
            "total_raw": len(rows),  # Tổng số dòng đọc vào ban đầu (len() đếm số phần tử của list)
            "valid_count": len(valid),  # Tổng số dòng hợp lệ duy nhất
            "duplicate_count": len(duplicates),  # Tổng số dòng bị cách ly do trùng mã
            "invalid_count": len(invalids),  # Tổng số dòng bị loại do lỗi định dạng
        },
    }


# ------------------------------------------------------------------------------
# HÀM 3: Lập bảng chỉ mục Dictionary theo mã giao dịch — Độ phức tạp O(n)
# Mục đích: Đổi cách lưu từ List (tìm kiếm tốn O(n)) sang Dictionary (bảng băm, tra cứu chỉ tốn O(1) trung bình)
# ------------------------------------------------------------------------------
def build_index(valid_rows):
    """Lập chỉ mục mã giao dịch từ các bản ghi hợp lệ, duy nhất."""
    chi_muc = {}  # Khởi tạo Dictionary rỗng để làm bảng chỉ mục (cấu trúc cặp khóa -> giá trị)
    for row in valid_rows:  # Duyệt tuần tự từng giao dịch hợp lệ trong danh sách — O(n)
        # Đặt khóa (key) là mã giao dịch và giá trị (value) là toàn bộ bản ghi đó
        # Vì bước tiền xử lý đã cách ly hết DUPLICATE nên chắc chắn không bị trùng khóa hay ghi đè dữ liệu
        chi_muc[row["transaction_id"]] = row
    return chi_muc  # Trả về bảng chỉ mục hoàn chỉnh


# ------------------------------------------------------------------------------
# HÀM 4: Đối soát cấp độ 1 (Exact Matching) bằng Dictionary + Set — Độ phức tạp thuần O(n + m) trung bình
#   Bước 1: Lập chỉ mục Dictionary cho cả 2 nguồn (bank_index, enterprise_index)
#   Bước 2: Chuyển tập khóa thành Set và dùng phép giao (&), phép hiệu (-) để phân loại mã trong 1 lượt
#   Bước 3: Với mã chung -> so sánh đủ 5 trường còn lại để tách matched và mismatched
#   Bước 4: Với mã chỉ có 1 bên -> gom vào bank_only và enterprise_only để bàn giao cho Module 3
# ------------------------------------------------------------------------------
def exact_matching(bank_valid, enterprise_valid):
    """Chia kết quả thành cặp khớp, cặp lệch và hai tập giao dịch chỉ có một nguồn."""
    # Bước 1: Lập chỉ mục Dictionary cho 2 nguồn để về sau lấy bản ghi theo mã chỉ tốn O(1) thay vì quét vòng lặp lồng nhau O(n * m)
    bank_index = build_index(bank_valid)  # Lập chỉ mục cho n giao dịch ngân hàng — O(n)
    enterprise_index = build_index(enterprise_valid)  # Lập chỉ mục cho m giao dịch doanh nghiệp — O(m)

    # Bước 2: Trích xuất toàn bộ khóa (mã giao dịch) và chuyển thành cấu trúc Set (tập hợp không trùng, hỗ trợ phép toán tập hợp cực nhanh)
    bank_ids = set(bank_index.keys())  # Tập hợp mã giao dịch của ngân hàng — O(n)
    enterprise_ids = set(enterprise_index.keys())  # Tập hợp mã giao dịch của doanh nghiệp — O(m)

    # Dùng trực tiếp 3 phép toán tập hợp (Set) chuẩn trong Python:
    common_ids = bank_ids & enterprise_ids  # Phép giao (&): giữ các mã có mặt ở CẢ HAI nguồn — O(min(n, m)) trung bình
    only_bank_ids = bank_ids - enterprise_ids  # Phép hiệu (-): giữ các mã CHỈ CÓ ở ngân hàng, không có ở doanh nghiệp — O(n) trung bình
    only_enterprise_ids = enterprise_ids - bank_ids  # Phép hiệu (-): giữ các mã CHỈ CÓ ở doanh nghiệp, không có ở ngân hàng — O(m) trung bình

    # Khởi tạo 4 list rỗng tương ứng với 4 nhóm kết quả chuẩn của bước đối soát cấp độ 1
    matched = []  # Chứa cặp giao dịch cùng mã và khớp tuyệt đối cả 6 trường (xong ở cấp độ 1)
    mismatched = []  # Chứa cặp cùng mã nhưng có ít nhất 1 trường bị lệch (bàn giao Module 3 kiểm tra ngưỡng Tolerance)
    bank_only = []  # Chứa giao dịch chỉ có ở ngân hàng (bàn giao Module 3 tìm ứng viên khác mã bằng Smart Matching)
    enterprise_only = []  # Chứa giao dịch chỉ có ở doanh nghiệp (bàn giao Module 3 tìm ứng viên khác mã bằng Smart Matching)

    # Bước 3: Duyệt qua từng mã chung để so sánh chi tiết các trường dữ liệu
    # Lưu ý: duyệt thẳng trên Set common_ids, KHÔNG bọc sorted(common_ids) vì sắp xếp tốn O(n log n) sẽ phá vỡ độ phức tạp O(n + m)
    for tx_id in common_ids:
        b = bank_index[tx_id]  # Tra cứu nhanh bản ghi phía ngân hàng trong O(1) trung bình nhờ bảng chỉ mục
        e = enterprise_index[tx_id]  # Tra cứu nhanh bản ghi phía doanh nghiệp trong O(1) trung bình nhờ bảng chỉ mục

        # So sánh đồng thời 5 trường còn lại (trường transaction_id đã chắc chắn giống nhau nhờ phép giao Set ở trên)
        # Biến khop_hoan_toan mang giá trị True khi và chỉ khi CẢ 5 phép so sánh "==" đều đúng
        khop_hoan_toan = (
            b["amount"] == e["amount"]  # So sánh số tiền (đều là kiểu int)
            and b["transaction_date"] == e["transaction_date"]  # So sánh ngày giao dịch (YYYY-MM-DD)
            and b["transaction_time"] == e["transaction_time"]  # So sánh giờ giao dịch (HH:MM:SS)
            and b["status"] == e["status"]  # So sánh trạng thái giao dịch (SUCCESS/FAILED/PENDING)
            and b["account_id"] == e["account_id"]  # So sánh mã tài khoản
        )

        if khop_hoan_toan:  # Nếu cả 6/6 trường trùng khớp tuyệt đối
            matched.append({"bank": b, "enterprise": e})  # Lưu thành 1 cặp dict {"bank": ..., "enterprise": ...} vào nhóm matched
        else:  # Nếu cùng mã nhưng lệch ít nhất 1 trong 5 trường trên
            mismatched.append({"bank": b, "enterprise": e})  # Đưa cặp lệch vào nhóm mismatched để Module 3 xử lý tiếp

    # Bước 4: Gom các giao dịch đơn lẻ chỉ xuất hiện ở 1 phía vào danh sách tương ứng
    for tx_id in only_bank_ids:  # Duyệt từng mã chỉ có ở ngân hàng
        bank_only.append(bank_index[tx_id])  # Tra cứu bản ghi từ bank_index rồi thêm vào bank_only

    for tx_id in only_enterprise_ids:  # Duyệt từng mã chỉ có ở doanh nghiệp
        enterprise_only.append(enterprise_index[tx_id])  # Tra cứu bản ghi từ enterprise_index rồi thêm vào enterprise_only

    # Trả về từ điển gồm đúng 4 khóa bàn giao chuẩn cho Module 3 (không tạo flat_results tránh trùng lặp) kèm bảng đếm set_stats
    return {
        "matched": matched,  # Các cặp khớp hoàn toàn
        "mismatched": mismatched,  # Các cặp cùng mã nhưng có sai lệch
        "bank_only": bank_only,  # Các giao dịch chỉ có ở ngân hàng
        "enterprise_only": enterprise_only,  # Các giao dịch chỉ có ở doanh nghiệp
        "set_stats": {  # Thống kê số lượng từng nhóm để tiện kiểm tra và in báo cáo
            "common": len(common_ids),  # Tổng số mã chung ở cả 2 nguồn
            "matched": len(matched),  # Số cặp khớp hoàn toàn 6/6 trường
            "mismatched": len(mismatched),  # Số cặp cùng mã nhưng có sai lệch
            "only_bank": len(only_bank_ids),  # Số giao dịch chỉ có ở ngân hàng
            "only_enterprise": len(only_enterprise_ids),  # Số giao dịch chỉ có ở doanh nghiệp
        },
    }


# Đặt thêm 2 tên gọi ngắn (bí danh) trỏ tới cùng 2 hàm chính để tương thích với các ô gọi hàm khác trong Notebook tổng
preprocess = preprocess_data
exact_match = exact_matching                                    # Bí danh tương thích khung Notebook


# ------------------------------------------------------------ 0. CẤU HÌNH
# khâu đối soát nâng cao quy ước: 1.000đ và 5 phút, Smart dùng chung ngưỡng với Tolerance.
# Đổi ngưỡng ở đây hoặc truyền tham số, không phải sửa code bên dưới.
AMOUNT_TOLERANCE = 1_000          # Ngưỡng lệch tiền (VND); biên "không quá" nên so bằng <=
TIME_TOLERANCE_MINUTES = 5        # Ngưỡng lệch giờ (phút); biên "không quá" nên so bằng <=

WEIGHTS = {"amount": 40, "account": 30, "time": 20, "status": 10}  # Trọng số tương đồng, tổng 100 điểm
MIN_SCORE = 70  # Điểm tối thiểu để thành ứng viên khi dùng Weighted Scoring

# khâu đối soát nâng cao quy ước: quy tắc chính là bản cơ bản (mode="co_ban"); khi bật Weighted Scoring
# thì dùng phương án C. GOC, A, B được giữ lại để so sánh và kiểm thử (Bảng PL3.2 trong Word).
#   GOC: quy tắc "đề xuất từ 70", không bắt buộc gì (rủi ro: nhận cặp khác tài khoản)
#   A: bắt buộc cùng tài khoản, điểm >= 70
#   B: không bắt buộc gì, điểm >= 80
#   C: bắt buộc cùng tài khoản VÀ thời gian trong ngưỡng, điểm >= 70 (khuyến nghị)
PHUONG_AN = {  # Bảng cấu hình 4 phương án chấm điểm, tra theo tên phương án
    "GOC": {"bat_buoc_cung_tk": False, "bat_buoc_thoi_gian": False, "min_score": 70},  # Không điều kiện bắt buộc
    "A": {"bat_buoc_cung_tk": True, "bat_buoc_thoi_gian": False, "min_score": 70},    # Bắt buộc cùng tài khoản
    "B": {"bat_buoc_cung_tk": False, "bat_buoc_thoi_gian": False, "min_score": 80},   # Chỉ nâng điểm sàn lên 80
    "C": {"bat_buoc_cung_tk": True, "bat_buoc_thoi_gian": True, "min_score": MIN_SCORE},     # Bắt buộc cùng TK và giờ (khâu đối soát nâng cao chọn)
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
    """Gọi hàm tổng hợp các chỉ tiêu tài chính."""
    return financial_summary(bank, enterprise, exact, advanced)    # Gọi hàm phân tích tài chính để lấy kết quả thống kê.

# PHÂN LOẠI MỨC ĐỘ ƯU TIÊN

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


# MERGE SORT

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


# HEAP VÀ TOP-K


def get_top_k(data, k=5):
    """Lấy k giao dịch có sai lệch tuyệt đối lớn nhất bằng cấu trúc dữ liệu Min-Heap."""

    # K là số lượng phần tử, không nhận số thực, chuỗi hay bool.
    if isinstance(k, bool) or not isinstance(k, int):
        raise TypeError("K phải là số nguyên.")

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

FIELDS_TO_COMPARE = ("transaction_id", "account_id", "amount", "transaction_date", "transaction_time", "status")

def exact_nested_loop(bank_valid, enterprise_valid):
    """Đối soát cấp 1 bằng vòng lặp lồng nhau, không dùng Dictionary/Set để ghép mã."""
    matched, mismatched, bank_only, enterprise_only = [], [], [], []
    for bank_row in bank_valid:  # Với mỗi dòng ngân hàng, quét tuần tự phía doanh nghiệp.
        enterprise_row = None
        for candidate in enterprise_valid:  # Đây là vòng quét đối chứng O(n*m).
            if candidate["transaction_id"] == bank_row["transaction_id"]:
                enterprise_row = candidate
                # Thoát vòng lặp.
                break
        if enterprise_row is None:  # Không tìm thấy cùng mã ở nguồn doanh nghiệp.
            bank_only.append(bank_row)
            # Chuyển sang lượt duyệt tiếp theo.
            continue
        is_exact = all(bank_row[field] == enterprise_row[field] for field in FIELDS_TO_COMPARE[1:])
        pair = {"bank": bank_row, "enterprise": enterprise_row}
        if is_exact:  # So sánh các trường còn lại sau khi mã đã khớp.
            matched.append(pair)
        else:
            mismatched.append(pair)
    for enterprise_row in enterprise_valid:  # Tìm các giao dịch chỉ có ở phía doanh nghiệp.
        # Xác định danh sách kết quả phù hợp.
        found = False
        for bank_row in bank_valid:
            if bank_row["transaction_id"] == enterprise_row["transaction_id"]:
                # Xác định danh sách kết quả phù hợp.
                found = True
                # Thoát vòng lặp.
                break
        if not found:
            enterprise_only.append(enterprise_row)
    common_count = len(matched) + len(mismatched)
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
    paired = {}
    for key in ("matched", "mismatched"):
        paired[key] = sorted(
            (row["bank"]["transaction_id"], row["enterprise"]["transaction_id"],
             tuple(row["bank"].get(f) for f in FIELDS_TO_COMPARE),
             tuple(row["enterprise"].get(f) for f in FIELDS_TO_COMPARE))
            for row in result[key]
        )
    bank_only = sorted((row["transaction_id"], tuple(row.get(f) for f in FIELDS_TO_COMPARE)) for row in result["bank_only"])
    enterprise_only = sorted((row["transaction_id"], tuple(row.get(f) for f in FIELDS_TO_COMPARE)) for row in result["enterprise_only"])
    return paired, bank_only, enterprise_only, result["set_stats"]


# ==============================================
# MODULE 6 — TÍCH HỢP VÀ GIAO DIỆN
#
# AI hỗ trợ: ChatGPT (OpenAI).
# Phạm vi: thiết kế pipeline, xây dựng CLI,
# tra cứu, lọc, xuất CSV và hiệu chỉnh mã nguồn.
# khâu tích hợp chịu trách nhiệm kiểm tra, đọc hiểu
# và giải thích mã nguồn trước khi bàn giao.
# ==============================================
# khâu tích hợp: adapter giao diện nối các hàm thật của khâu tiền xử lý và đối soát chính xác, khâu đối soát nâng cao và khâu phân tích tài chính.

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
        writer = csv.DictWriter(file, fieldnames=RESULT_FIELDS, extrasaction="ignore")
        writer.writeheader()  # Ghi tiêu đề cột kể cả khi danh sách rỗng.
        writer.writerows(rows)  # Ghi từng dòng phẳng.
    return path


def _quality_rows(prep, source_name):
    """Chuyển dữ liệu lỗi khâu tiền xử lý và đối soát chính xác thành dòng báo cáo."""

    rows = []

    # Duyệt hai nhóm dữ liệu bị cách ly.
    for bucket, status in (
        ("duplicates", "DUPLICATE"),
        ("invalids", "INVALID")
    ):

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

    return rows


def extract_discrepancies(flat_results):
    """Lấy các cặp đã đối chiếu có sai lệch số để khâu phân tích tài chính sắp xếp/ưu tiên."""
    return [
        row for row in flat_results
        if row.get("result_status") in {"WITHIN_TOLERANCE", "DISCREPANCY"}
        and row.get("absolute_difference") is not None
    ]


def run_pipeline_from_rows(bank_rows, enterprise_rows):
    """Chạy pipeline nghiệp vụ trên hai danh sách dòng CSV đã đọc."""
    bank_prep = preprocess_data(bank_rows, "BANK")  # khâu tiền xử lý và đối soát chính xác chuẩn hóa và tách dòng lỗi.
    enterprise_prep = preprocess_data(enterprise_rows, "ENTERPRISE")
    exact = exact_matching(bank_prep["valid"], enterprise_prep["valid"])  # khâu tiền xử lý và đối soát chính xác đối soát cấp 1.
    advanced = advanced_match(exact)  # khâu đối soát nâng cao xử lý ngưỡng và đề xuất ứng viên khác mã.
    flat_results = combine_results(exact, advanced)  # khâu đối soát nâng cao tạo schema phẳng cho khâu phân tích tài chính/khâu tích hợp.
    stats = financial_summary(bank_prep["valid"], enterprise_prep["valid"], exact, advanced)  # khâu phân tích tài chính thống kê.
    discrepancies = extract_discrepancies(flat_results)  # Adapter khâu tích hợp lấy các sai lệch có cặp.
    sorted_discrepancies = merge_sort(discrepancies)  # khâu phân tích tài chính sắp xếp bằng Merge Sort.
    top_k = get_top_k(discrepancies, 5)  # khâu phân tích tài chính lấy tối đa 5 sai lệch lớn nhất bằng Heap.
    quality_rows = _quality_rows(bank_prep, "BANK") + _quality_rows(enterprise_prep, "ENTERPRISE")
    export_rows = [dict(row, source="MATCHING") for row in flat_results] + quality_rows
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
    return run_pipeline_from_rows(bank_rows, enterprise_rows)


def cli():
    """Giao diện dòng lệnh của ReconcilePro."""

    print("===== RECONCILEPRO =====")

    # Chọn quy mô dữ liệu.
    size = input(
        "Chọn bộ dữ liệu (100/1000/10000): "
    ).strip()

    # Kiểm tra lựa chọn.
    if size not in {str(n) for n in DATA_SIZES}:
        print("Quy mô không hợp lệ.")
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
        print("Không thể chạy đối soát:", exc)
        return

    print("Đối soát hoàn tất.")

    # Lặp menu cho đến khi người dùng chọn thoát.
    while True:

        print("\n===== MENU CHỨC NĂNG =====")
        print("1. Xem thống kê tài chính")
        print("2. Xem Top 5 giao dịch sai lệch")
        print("3. Tra cứu mã giao dịch")
        print("4. Xuất báo cáo CSV")
        print("5. Lọc theo trạng thái")
        print("6. Xem kết quả đối soát")
        print("0. Thoát")

        # Xác định lựa chọn chức năng từ người dùng.
        choice = input("Chọn chức năng: ").strip()

        if choice == "1":

            # Hiển thị cấu trúc kết quả dễ đọc.
            pprint(pipeline["statistics"])

        elif choice == "2":

            # Hiển thị cấu trúc kết quả dễ đọc.
            pprint(pipeline["top_k"])

        elif choice == "3":

            key = input("Nhập mã giao dịch: ")

            # Xác định danh sách kết quả phù hợp.
            found = search_transaction(
                pipeline["results"], key
            )

            print("Số kết quả:", len(found))
            # Hiển thị cấu trúc kết quả dễ đọc.
            pprint(found)

        elif choice == "4":

            # Xác định đường dẫn tệp kết quả.
            path = (
                RESULT_DIR
                / f"bao_cao_size_{size}.csv"
            )

            try:
                output = export_csv(
                    pipeline["results"], path
                )
                print("Đã xuất:", output)

            except OSError as exc:
                print("Không thể xuất báo cáo:", exc)

        elif choice == "5":

            # Xác định trạng thái giao dịch.
            status = input("Nhập trạng thái: ")

            # Xác định danh sách kết quả phù hợp.
            found = filter_by_status(
                pipeline["results"], status
            )

            print("Số kết quả:", len(found))
            # Hiển thị cấu trúc kết quả dễ đọc.
            pprint(found[:20])

        elif choice == "6":

            print(
                "Tổng số dòng:",
                len(pipeline["results"])
            )

            # Chỉ hiển thị 20 dòng để tránh quá dài.
            pprint(pipeline["results"][:20])

        elif choice == "0":

            print("Đã kết thúc chương trình.")
            # Thoát vòng lặp.
            break

        else:

            print("Lựa chọn không hợp lệ.")
