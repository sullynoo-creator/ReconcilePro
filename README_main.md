# ReconcilePro

**ReconcilePro** là ứng dụng trình diễn quy trình đối soát giao dịch giữa ngân hàng và doanh nghiệp, được xây dựng bằng Python và Streamlit. Ứng dụng sử dụng dữ liệu mẫu được tạo có tính tái lập với `seed = 42`, phục vụ việc minh họa quy trình đối soát, tra cứu kết quả và so sánh hiệu năng thuật toán.

## 1. Chức năng chính

Ứng dụng gồm 6 trang:

1. **Tổng quan:** Hiển thị thông tin và các chỉ số tổng quan của phiên đối soát.
2. **Kết quả đối soát:** Xem kết quả ghép nối và trạng thái các giao dịch.
3. **Top-K:** Hiển thị các kết quả nổi bật theo tiêu chí xếp hạng.
4. **Tra cứu:** Tìm kiếm và lọc thông tin giao dịch.
5. **CTDL & Giải thuật:** Giới thiệu cấu trúc dữ liệu, thuật toán và kết quả thực nghiệm.
6. **Xuất báo cáo:** Tải dữ liệu kết quả đối soát dưới dạng CSV.

Ứng dụng hỗ trợ ba quy mô dữ liệu: **100, 1.000 và 10.000 giao dịch**.

## 2. Thuật toán và nội dung học thuật

- Phương pháp chính của Exact Matching sử dụng **Dictionary kết hợp với Set** để hỗ trợ đối chiếu giao dịch.
- **Nested Loop** (duyệt tuần tự bằng vòng lặp lồng nhau) được sử dụng làm phương pháp đối chứng trong phần thực nghiệm, không phải phương pháp chính.
- Kết quả benchmark được lấy từ dữ liệu đo trong Notebook (trung bình 5 lượt chạy).
- Plotly, HTML/CSS và Streamlit được sử dụng cho phần giao diện và trực quan hóa; đây không phải là các thuật toán đối soát.

## 3. Cấu trúc dự án

| Tệp / thư mục | Mô tả |
|---|---|
| `app.py` | Mã nguồn giao diện Streamlit, gồm 6 trang chức năng. |
| `thuat_toan.py` | Cài đặt các thuật toán và xử lý đối soát. |
| `requirements.txt` | Danh sách thư viện Python cần thiết. |
| `.streamlit/config.toml` | Cấu hình giao diện Streamlit. |
| `test_app_v3.py` | Kiểm thử tự động các thành phần giao diện bằng Streamlit AppTest. |
| `KIEM_THU_V3.txt` | Ghi nhận kết quả và phạm vi kiểm thử. |

## 4. Cài đặt và chạy ứng dụng

Yêu cầu **Python 3.12**.

Mở Terminal tại thư mục dự án và chạy:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Sau khi khởi chạy, Streamlit sẽ cung cấp địa chỉ để mở ứng dụng trên trình duyệt.

## 5. Kiểm thử

Chạy bộ kiểm thử tự động bằng lệnh:

```bash
python test_app_v3.py
```

Phạm vi kiểm thử gồm 6 trang ứng dụng trên các quy mô dữ liệu 100, 1.000 và 10.000; kiểm tra KPI, trạng thái, lọc dữ liệu, Top-K, tra cứu, chức năng tải và xuất CSV.

Việc kiểm tra bố cục trực quan trên trình duyệt, điện thoại và máy chiếu nên được thực hiện thêm trước khi trình diễn chính thức.
