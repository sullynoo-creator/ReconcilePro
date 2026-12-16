# ReconcilePro – Nhóm 6
Mã lõi trích nguyên văn từ Cell 7 của BAF713_261_D01_Nhom6_ReconcilePro(3).ipynb.

## Deploy
1. Tạo repository GitHub, upload app.py, thuat_toan.py, requirements.txt, README.md và .streamlit/config.toml (không upload ZIP nguyên).
2. Mở https://share.streamlit.io/ và kết nối GitHub. Chọn repository, branch main, main file app.py, rồi Deploy.
3. Mở link được cấp, chọn 100, 1000, 10000 lần lượt và chạy đối soát. Kiểm tra các tab và tải CSV.

## Offline
Python 3.11 hoặc 3.12: `python -m pip install -r requirements.txt` rồi `python -m streamlit run app.py`.

## Xác minh
Đã kiểm tra cú pháp app.py và chạy lõi trên cả ba quy mô: 108, 1008, 10008 dòng; 12 cột; Top-5 có 5 dòng. Chưa chạy giao diện Streamlit do môi trường kiểm tra chưa cài Streamlit. Benchmark hiển thị là số liệu lưu từ Notebook, không phải đo trên cloud. Không đưa dữ liệu khách hàng thật lên ứng dụng.
