# ReconcilePro V3.0 — Nhóm 6 · BAF713

Ứng dụng trình diễn đối soát giao dịch ngân hàng – doanh nghiệp, dữ liệu Python seed 42.
V3 nâng cấp giao diện Banking + FinTech; **không thay đổi mã lõi**.

## Cập nhật ứng dụng đang chạy trên nhánh ui-v2

1. Tải và giải nén ZIP. Mở repository ReconcilePro trên GitHub, chọn nhánh ui-v2.
2. Thay nội dung `app.py` bằng file app.py mới; commit.
3. Thay nội dung `requirements.txt` bằng file mới; commit. Bản mới bổ sung Plotly.
4. Mở thư mục `.streamlit`, thay nội dung `config.toml` bằng file trong ZIP; commit.
   Nếu chưa có file, dùng Add file → Create new file → nhập tên `.streamlit/config.toml`.
5. Giữ nguyên `thuat_toan.py` nếu đang sử dụng bản lõi từ ReconcilePro_Streamlit.zip cũ.
   Nếu chưa chắc, dùng file thuat_toan.py có sẵn trong ZIP mới (bản từ Notebook Run All).
6. Chờ Streamlit Community Cloud tự cập nhật, hoặc chọn Reboot app trong phần quản lý app.
   Mở lại link V2, kiểm tra cả ba quy mô và sáu trang trước khi gộp nhánh vào main.
   Không upload nguyên ZIP lên GitHub thay cho các file riêng.
7. Nếu cập nhật nhiều file, nên tạo một commit chứa cả app.py, requirements.txt và config.toml
   để tránh lỗi tạm thời do thiếu Plotly. Dùng Python 3.12.

## Chạy trên máy tính

Mở Terminal tại thư mục đã giải nén:
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Cấu trúc

- app.py: giao diện 6 trang (Tổng quan, Kết quả đối soát, Top-K, Tra cứu, CTDL & Giải thuật, Xuất báo cáo).
- thuat_toan.py: giữ nguyên từng byte so với gói Streamlit cũ; nội dung trùng Cell 7 của Notebook Run All.
- requirements.txt: phiên bản thư viện đã kiểm thử.
- .streamlit/config.toml: theme sáng và sidebar navy riêng.
- test_app_v3.py: kiểm thử tự động UI bằng Streamlit AppTest.
- KIEM_THU_V3.txt: kết quả và phạm vi kiểm thử.

## Nội dung học thuật

Nested Loop chỉ xuất hiện ở phần thực nghiệm đối chứng Exact Matching, cách gọi tiếng Việt
là duyệt tuần tự bằng vòng lặp lồng nhau. Phương pháp chính của Exact Matching vẫn là Dictionary + Set.
Benchmark lấy bảng số đo Run All (trung bình 5 lượt, tỷ số đã lưu trong Notebook), không đo lại trên web.
Không có quy mô 20 trong ứng dụng chính; dữ liệu đó vẫn có thể dùng làm demo/kiểm thử riêng trong Notebook.
Plotly, HTML/CSS và Streamlit chỉ là công cụ hiển thị, không phải thuật toán đối soát.

## Kiểm thử

```bash
python test_app_v3.py
```

Đã chạy Python 3.12 + Streamlit AppTest, gồm 6 trang ở từng quy mô 100/1.000/10.000;
kiểm tra KPI, trạng thái, lọc dữ liệu, giữ kết quả cũ khi chọn quy mô chưa chạy,
Top-K, tra cứu, nút tải và xuất CSV đúng 12 cột, 108/1008/10008 dòng.
Chưa xác minh render trực quan bằng trình duyệt vì môi trường không có Chromium thực thi;
chưa deploy lên link GitHub/Streamlit của nhóm. Cần kiểm tra bố cục trên điện thoại và máy chiếu.
