"""ReconcilePro V3 — giao diện trình diễn học phần BAF713.

Giao diện chỉ gọi các hàm trong thuat_toan.py; không thay đổi quy tắc
đối soát, dữ liệu hay kết quả nghiệp vụ của Notebook đã kiểm thử.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import thuat_toan as tt

# 1. Cấu hình chung và màu nhận diện thống nhất giữa bảng, biểu đồ.
st.set_page_config(page_title="ReconcilePro", page_icon="🏦", layout="wide")
NAVY = "#17365D"
BG = "#F4F7FB"
BLUE = "#2563EB"
RED = "#B52032"
SIZES = (100, 1000, 10000)
PAGES = ["Tổng quan", "Kết quả đối soát", "Top-K sai lệch", "Tra cứu",
         "CTDL & Giải thuật", "Xuất báo cáo"]
STATUSES = ["MATCHED", "WITHIN_TOLERANCE", "DISCREPANCY", "REVIEW_REQUIRED",
            "ONLY_BANK", "ONLY_ENTERPRISE", "DUPLICATE", "INVALID"]
VI = dict(zip(STATUSES, ["Khớp hoàn toàn", "Trong ngưỡng", "Ngoài ngưỡng",
                       "Cần xác minh", "Chỉ có ở ngân hàng", "Chỉ có ở doanh nghiệp",
                       "Trùng lặp", "Không hợp lệ"]))
COLORS = dict(zip(STATUSES, ["#15803D", "#0D9488", RED, "#B77916",
                            BLUE, "#7C3AED", "#64748B", "#881337"]))
HEADERS = dict(zip(tt.RESULT_FIELDS, ["Mã GD ngân hàng", "Mã GD doanh nghiệp",
    "Tiền ngân hàng (VNĐ)", "Tiền doanh nghiệp (VNĐ)", "Chênh lệch (VNĐ)",
    "Sai lệch tuyệt đối (VNĐ)", "Lệch thời gian (giây)", "Trạng thái", "Lý do",
    "Điểm tương đồng", "Ứng viên", "Nguồn"]))
HEADERS.update({"source_name": "Nguồn", "total_raw": "Tổng bản ghi",
                "valid_count": "Hợp lệ", "duplicate_count": "Trùng lặp",
                "invalid_count": "Không hợp lệ", "transaction_id": "Mã giao dịch",
                "account_id": "Mã tài khoản", "amount": "Số tiền (VNĐ)",
                "transaction_date": "Ngày giao dịch", "transaction_time": "Giờ giao dịch",
                "status": "Trạng thái giao dịch"})

# Chỉ dùng HTML/CSS tĩnh cho phần trình bày; các điều khiển vẫn là Streamlit.
st.markdown("""
<style>
.stApp {background:#F4F7FB;}
[data-testid="stMainBlockContainer"] {max-width:1440px;padding-top:2.1rem;padding-bottom:2rem;}
[data-testid="stSidebar"] {background:#102A43;}
[data-testid="stSidebar"] [role="radiogroup"] {gap:4px;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:9px 10px;border-radius:8px;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#294967;}
.rp-brand {color:#fff;font-size:25px;font-weight:750;letter-spacing:-.8px;line-height:1.2;}
.rp-brand-sub {color:#C9D9EA;font-size:12px;margin:5px 0 12px;}
.rp-header {display:flex;justify-content:space-between;align-items:center;gap:15px;
 flex-wrap:wrap;border-bottom:1px solid #D9E3EF;padding:0 0 14px;margin-bottom:8px;}
.rp-header h1 {font-size:clamp(26px,3vw,38px);color:#17365D;line-height:1.15;padding:0;margin:0;}
.rp-header p {font-size:14px;color:#53687D;margin:6px 0 0;}
.rp-run {display:inline-block;border:1px solid #C7E5D2;background:#E8F6EE;
color:#166534;border-radius:6px;padding:7px 12px;font-size:13px;font-weight:600;}
.rp-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:8px 0 14px;}
.rp-kpi {background:white;border:1px solid #DCE5F0;border-top:3px solid #2563EB;
border-radius:10px;padding:16px;min-height:118px;box-sizing:border-box;}
.rp-kpi-label {font-size:13px;color:#53687D;min-height:39px;}
.rp-kpi-value {font-size:clamp(16px,1.65vw,25px);font-weight:750;color:#17365D;
font-variant-numeric:tabular-nums;overflow-wrap:anywhere;line-height:1.2;}
.rp-kpi-unit {font-size:12px;color:#65758B;margin-top:7px;}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:12px;background:#fff;}
[data-testid="stMetric"] {background:white;border:1px solid #DCE5F0;border-radius:10px;padding:14px;}
[data-testid="stMetricValue"] {font-size:clamp(18px,2vw,27px);color:#17365D;}
@media(max-width:1050px){.rp-grid{grid-template-columns:repeat(2,minmax(0,1fr));}}
@media(max-width:480px){.rp-grid{grid-template-columns:1fr;}.rp-kpi{min-height:96px;}}
</style>
""", unsafe_allow_html=True)


# 2. Hàm hỗ trợ trình bày. Không thay đổi giá trị bên trong kết quả lõi.
def fmt(value):
    """Hiển thị số tiền theo cách viết Việt Nam; giữ nguyên giá trị lỗi."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return "—"
    try:
        return f"{float(value):,.0f}".replace(",", ".")
    except (ValueError, TypeError, OverflowError):
        return str(value)


def status_label(code):
    """Tên tiếng Việt kèm mã chuẩn để dễ đối chiếu Notebook."""
    return f"{VI.get(code, code)} ({code})"


def show_table(rows, result=False):
    """Hiển thị bảng; giữ cột số thật để người xem sắp xếp đúng."""
    table = pd.DataFrame(rows, columns=tt.RESULT_FIELDS if result else None)
    if table.empty:
        st.info("Không có dòng dữ liệu phù hợp.")
        return
    # Cột có số tiền lỗi (ví dụ 'abc') phải chuyển sang chuỗi để Arrow đọc được.
    # Cột chỉ có số vẫn giữ kiểu số, không biến thành chuỗi định dạng.
    configs = {}
    money_fields = ["bank_amount", "enterprise_amount", "amount_difference",
                    "absolute_difference", "amount"]
    for col in money_fields:
        if col in table:
            converted = pd.to_numeric(table[col], errors="coerce")
            if (table[col].notna() & converted.isna()).any():
                table[col] = table[col].map(lambda v: "" if v is None else fmt(v))
            else:
                table[col] = converted
                configs[HEADERS[col]] = st.column_config.NumberColumn(format="localized")
    # Chuẩn hóa kiểu dữ liệu hỗn hợp (vd. danh sách ứng viên) chỉ để hiển thị.
    for col in table.select_dtypes(include=["object"]).columns:
        table[col] = table[col].map(lambda v: "" if v is None else str(v))
    if "result_status" in table:
        table["result_status"] = table["result_status"].map(status_label)
    table = table.rename(columns=HEADERS)
    if "Trạng thái" in table:
        # Màu trạng thái giống biểu đồ. Styler chỉ định dạng, không sửa dữ liệu.
        def shade(value):
            code = value.rsplit("(", 1)[-1].rstrip(")")
            return f"color: {COLORS.get(code, NAVY)}; font-weight: 600"
        table = table.style.map(shade, subset=["Trạng thái"])
    st.dataframe(table, hide_index=True, width="stretch", column_config=configs)


def draw(figure, height=325, key=None):
    """Bỏ thanh công cụ thừa nhưng vẫn giữ hover, zoom và tải ảnh."""
    figure.update_layout(
        font=dict(family="Arial, sans-serif", color=NAVY, size=13),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=height, margin=dict(l=10, r=16, t=12, b=15),
        showlegend=False, hoverlabel=dict(bgcolor="white", font_color=NAVY))
    st.plotly_chart(figure, width="stretch", theme=None, key=key,
                    config={"displaylogo": False, "scrollZoom": False})


def metric_cards(stats):
    """Bốn chỉ số tiền tệ lấy trực tiếp từ financial_summary."""
    items = [
        ("Tổng tiền ngân hàng", "total_bank", BLUE),
        ("Tổng tiền doanh nghiệp", "total_enterprise", "#0D9488"),
        ("Chênh lệch ròng", "net_discrepancy", NAVY),
        ("Sai lệch ngoài ngưỡng", "discrepancy_outside_tolerance", RED),
    ]
    cards = []
    for label, field, color in items:
        value = stats[field]
        if field == "net_discrepancy" and value < 0:
            color = RED
        cards.append(f'<div class="rp-kpi" style="border-top-color:{color}">'
                     f'<div class="rp-kpi-label">{label}</div>'
                     f'<div class="rp-kpi-value" style="color:{color}">{fmt(value)}</div>'
                     '<div class="rp-kpi-unit">VNĐ</div></div>')
    st.markdown('<div class="rp-grid">' + "".join(cards) + '</div>', unsafe_allow_html=True)


# 3. Điều khiển: sinh dữ liệu seed cố định, chỉ chạy lại khi nhấn nút.
st.sidebar.markdown('<div class="rp-brand">ReconcilePro</div>'
                    '<div class="rp-brand-sub">Hệ thống đối soát giao dịch<br>HUB · BAF713 · Nhóm 6</div>',
                    unsafe_allow_html=True)
st.sidebar.markdown("**Thiết lập đối soát**")
size = st.sidebar.selectbox("Quy mô giao dịch gốc", SIZES, format_func=fmt)
st.sidebar.caption("Dữ liệu mô phỏng · Seed = 42")
if st.sidebar.button("Chạy đối soát", type="primary", width="stretch", key="run_btn"):
    try:
        with st.spinner("Đang đối soát hai nguồn dữ liệu..."):
            bank, enterprise, _ = tt.generate_data(size, seed=42)
            pipeline = tt.run_pipeline_from_rows(bank, enterprise)
            # Chỉ ghi kết quả mới khi toàn bộ pipeline chạy thành công.
            st.session_state["run"] = (size, pipeline)
        st.sidebar.success("Đối soát hoàn tất")
    except Exception as exc:
        st.error(f"Không thể đối soát: {exc}")

st.sidebar.divider()
page = st.sidebar.radio("Điều hướng", PAGES, key="rp_navigation")
st.sidebar.divider()
st.sidebar.caption("V3.0 · Phiên bản trình diễn")

# Màn hình ban đầu hướng dẫn thao tác, chưa hiển thị số liệu giả.
descriptions = {
    "Tổng quan": "Theo dõi chất lượng dữ liệu và chênh lệch giữa hai nguồn.",
    "Kết quả đối soát": "Lọc và kiểm tra toàn bộ dòng báo cáo.",
    "Top-K sai lệch": "Ưu tiên các cặp có sai lệch định lượng lớn nhất.",
    "Tra cứu": "Tìm chính xác mã giao dịch từ một trong hai nguồn.",
    "CTDL & Giải thuật": "Minh họa các cấu trúc dữ liệu và thực nghiệm hiệu năng.",
    "Xuất báo cáo": "Tải kết quả đối soát theo định dạng CSV chuẩn.",
}
run = st.session_state.get("run")
run_label = (f'<span class="rp-run">{fmt(run[0])} giao dịch gốc · Đã xử lý</span>'
             if run else "")
st.markdown(f'<div class="rp-header"><div><h1>{html.escape(page)}</h1>'
            f'<p>{html.escape(descriptions[page])}</p></div>{run_label}</div>',
            unsafe_allow_html=True)

if run is None:
    st.info("Chọn quy mô 100, 1.000 hoặc 10.000 ở sidebar rồi nhấn Chạy đối soát.")
    st.write("ReconcilePro so sánh giao dịch ngân hàng và doanh nghiệp, phân loại kết quả, "
             "phát hiện sai lệch, hỗ trợ tra cứu và xuất báo cáo.")
    st.stop()

active, p = run
if active != size:
    st.warning(f"Đang xem kết quả {fmt(active)} giao dịch. Nhấn Chạy đối soát để cập nhật quy mô {fmt(size)}.")
rows = p["results"]
stats = p["statistics"]
df = pd.DataFrame(rows, columns=tt.RESULT_FIELDS)
counts = df["result_status"].value_counts().reindex(STATUSES, fill_value=0)
eligible = tt.extract_discrepancies(rows)


# 4. Tổng quan: 4 KPI, tỷ lệ khớp và phân bố 8 trạng thái.
if page == "Tổng quan":
    metric_cards(stats)
    left, right = st.columns([1, 1.65], gap="medium")
    with left:
        with st.container(border=True):
            st.markdown("**Tỷ lệ khớp hoàn toàn**")
            matched = stats["matched_count"]
            valid = stats["bank_valid_count"]
            rate = stats["matching_rate"]
            if valid:
                donut = go.Figure(go.Pie(
                    labels=["Khớp hoàn toàn", "Còn lại"], values=[matched, valid - matched],
                    hole=0.75, sort=False, marker_colors=[COLORS["MATCHED"], "#E2E8F0"],
                    textinfo="none", hovertemplate="%{label}: %{value:,}<extra></extra>"))
                donut.add_annotation(text=f"<b>{rate:.2f}%</b>".replace(".", ","),
                                     x=0.5, y=0.5, showarrow=False,
                                     font=dict(size=30, color=NAVY))
                draw(donut, 295, "match_rate")
                st.caption(f"{fmt(matched)} / {fmt(valid)} bản ghi ngân hàng hợp lệ")
            else:
                st.info("Không xác định: không có bản ghi ngân hàng hợp lệ.")
    with right:
        with st.container(border=True):
            st.markdown("**Phân bố kết quả đối soát**")
            bar = go.Figure(go.Bar(
                y=[VI[s] for s in STATUSES], x=[int(counts[s]) for s in STATUSES],
                orientation="h", marker_color=[COLORS[s] for s in STATUSES],
                customdata=STATUSES, text=[fmt(counts[s]) for s in STATUSES],
                textposition="outside", cliponaxis=False,
                hovertemplate="%{y} (%{customdata}): %{x:,} dòng<extra></extra>"))
            bar.update_yaxes(autorange="reversed", automargin=True)
            bar.update_xaxes(showgrid=True, gridcolor="#E6ECF3",
                             range=[0, max(1, int(counts.max())) * 1.22])
            draw(bar, 295, "status_distribution")
            st.caption(f"{fmt(len(rows))} dòng báo cáo (không phải số giao dịch gốc)")
    a, b, c = st.columns(3)
    a.metric("Sai lệch tuyệt đối (cặp cùng mã)", fmt(stats["absolute_discrepancy"]) + " đ")
    b.metric("Tiền NH chưa có cặp xác nhận", fmt(stats["unmatched_bank_amount"]) + " đ")
    c.metric("Tiền DN chưa có cặp xác nhận", fmt(stats["unmatched_enterprise_amount"]) + " đ")
    with st.expander("Cách hiểu các chỉ tiêu"):
        st.write("Tổng tiền tính trên các bản ghi hợp lệ. Chênh lệch ròng = tổng ngân hàng − tổng doanh nghiệp. "
                 "Sai lệch tuyệt đối là tổng |NH − DN| của các cặp cùng mã. "
                 "Sai lệch ngoài ngưỡng chỉ tính nhóm DISCREPANCY; tiền chưa xác nhận được trình bày riêng. "
                 "Tỷ lệ khớp = số MATCHED / số bản ghi ngân hàng hợp lệ × 100%.")
    st.subheader("Chất lượng dữ liệu đầu vào")
    quality = [dict(p["bank"]["summary"], source="Ngân hàng"),
               dict(p["enterprise"]["summary"], source="Doanh nghiệp")]
    show_table(quality)
    with st.expander("Minh họa bản ghi trùng lặp / không hợp lệ"):
        quality_rows = [r for r in rows if r["result_status"] in ("DUPLICATE", "INVALID")]
        show_table(quality_rows, result=True)


# 5. Kết quả: lọc nhiều trạng thái, tìm mã chính xác, xem đủ 12 trường.
elif page == "Kết quả đối soát":
    col1, col2 = st.columns([2, 1])
    selected = col1.multiselect("Trạng thái (để trống = tất cả)", STATUSES, format_func=status_label)
    query = col2.text_input("Mã giao dịch chính xác", placeholder="VD: GD00001", key="filter_id")
    filtered = rows if not query.strip() else tt.search_transaction(rows, query)
    if selected:
        filtered = [row for row in filtered if row["result_status"] in selected]
    st.write(f"**{fmt(len(filtered))} / {fmt(len(rows))} dòng báo cáo**")
    st.caption("Nhấn tiêu đề cột để sắp xếp. Cột có giá trị lỗi được hiển thị dạng văn bản; "
               "CSV xuất báo cáo vẫn giữ dữ liệu gốc.")
    show_table(filtered, result=True)
    with st.expander("Ý nghĩa trạng thái"):
        for code in STATUSES:
            st.write(f"**{code}** — {VI[code]}")


# 6. Heap Top-K và Merge Sort: gọi thuật toán thực, không dùng sort thay thế.
elif page == "Top-K sai lệch":
    st.caption("Chỉ xét cặp WITHIN_TOLERANCE và DISCREPANCY có sai lệch số tiền xác định.")
    k = st.number_input("Số giao dịch ưu tiên (K)", min_value=1, max_value=100, value=5, step=1)
    top = tt.get_top_k(eligible, int(k))
    st.write(f"**{fmt(len(top))} / {fmt(len(eligible))} ứng viên**")
    if top:
        names = [f"{i + 1}. {r.get('bank_id') or r.get('enterprise_id')}" for i, r in enumerate(top)]
        values = [r["absolute_difference"] for r in top]
        fig = go.Figure(go.Bar(y=names, x=values, orientation="h",
                               marker_color=[COLORS[r["result_status"]] for r in top],
                               text=[fmt(v) for v in values], textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}: %{x:,} VNĐ<extra></extra>"))
        fig.update_yaxes(autorange="reversed", automargin=True)
        fig.update_xaxes(title="Sai lệch tuyệt đối (VNĐ)", gridcolor="#E6ECF3",
                         range=[0, max(1, max(values)) * 1.25])
        draw(fig, max(260, 32 * len(top) + 65), "topk")
        show_table(top, result=True)
    else:
        st.info("Không có ứng viên có sai lệch định lượng.")
    st.caption("Min-Heap giữ tối đa K phần tử; nếu đồng hạng, ưu tiên thứ tự đầu vào. "
               "Thứ tự các dòng đồng hạng có thể khác giữa các lần chạy.")
    with st.expander("Danh sách sai lệch đã sắp xếp bằng Merge Sort"):
        show_table(p["discrepancies"], result=True)


# 7. Tra cứu: dùng tìm kiếm tuyến tính của lõi, không bỏ dòng trùng mã.
elif page == "Tra cứu":
    with st.form("search"):
        code = st.text_input("Mã giao dịch", placeholder="VD: GD00001")
        submitted = st.form_submit_button("Tìm kiếm", type="primary")
    if submitted:
        if not code.strip():
            st.warning("Vui lòng nhập mã giao dịch.")
        else:
            found = tt.search_transaction(rows, code)
            if not found:
                st.warning("Không tìm thấy mã giao dịch.")
            else:
                st.success(f"Tìm thấy {fmt(len(found))} dòng.")
                show_table(found, result=True)
                for i, row in enumerate(found, 1):
                    with st.expander(f"Dòng {i} · {status_label(row['result_status'])}", expanded=(i == 1)):
                        l, r = st.columns(2)
                        l.metric("Ngân hàng", fmt(row["bank_amount"]))
                        r.metric("Doanh nghiệp", fmt(row["enterprise_amount"]))
                        st.write("Lý do:", row["reason"])
                        if row.get("candidates"):
                            st.write("Ứng viên:", str(row["candidates"]))


# 8. Học thuật: dữ liệu minh họa lấy từ đúng lần chạy hiện tại.
elif page == "CTDL & Giải thuật":
    bi = tt.build_index(p["bank"]["valid"])
    ei = tt.build_index(p["enterprise"]["valid"])
    bs, es = set(bi), set(ei)
    st.subheader("Cấu trúc dữ liệu trong hệ thống")
    with st.container(border=True):
        st.markdown("**List và Dictionary**")
        st.write("List lưu các bản ghi; Dictionary ánh xạ mã giao dịch → bản ghi, "
                 "hỗ trợ tra cứu khóa trung bình O(1). Tạo chỉ mục O(n).")
        if bi:
            key = next(iter(bi))
            st.code(f"bank_index[{key!r}] = {bi[key]!r}", language="python")
        show_table(p["bank"]["valid"][:5])
    with st.container(border=True):
        st.markdown("**Set — giao và hiệu tập hợp**")
        common, bank_only, ent_only = len(bs & es), len(bs - es), len(es - bs)
        for col, label, value in zip(st.columns(3),
                ["Mã chung", "Chỉ mã NH", "Chỉ mã DN"], [common, bank_only, ent_only]):
            col.metric(label, fmt(value))
        fig = go.Figure(go.Bar(x=["Mã chung", "Chỉ mã NH", "Chỉ mã DN"],
                               y=[common, bank_only, ent_only],
                               marker_color=["#0D9488", BLUE, "#7C3AED"],
                               text=[fmt(common), fmt(bank_only), fmt(ent_only)], textposition="auto",
                               hovertemplate="%{x}: %{y:,} mã<extra></extra>"))
        fig.update_yaxes(gridcolor="#E6ECF3")
        draw(fig, 240, "set_demo")
        st.caption("Đây là tập mã hợp lệ trước đối soát nâng cao; chung mã không đồng nghĩa khớp hoàn toàn.")
    with st.container(border=True):
        st.markdown("**Tuple — khóa ghép**")
        if ei:
            sample = next(iter(ei.values()))
            st.code(repr((sample["account_id"], sample["status"])), language="python")
        st.write("Ví dụ khóa nhóm (tài khoản, trạng thái) khi đối soát thông minh ở chế độ cơ bản.")
        st.markdown("**Min-Heap và Merge Sort**")
        st.write("Heap giữ K ứng viên lớn nhất; Merge Sort sắp xếp toàn bộ ứng viên sai lệch giảm dần.")
        st.code("Chưa đủ K → thêm vào Heap\nĐủ K → so với gốc nhỏ nhất\nƯu tiên cao hơn → thay gốc\nSắp xếp K kết quả giảm dần", language=None)
        st.caption("Heap: O(r log K + K log K), bộ nhớ phụ O(K), K ≥ 2; K = 1 duyệt O(r). "
                   "Merge Sort: O(r log r), bộ nhớ phụ O(r). r là số ứng viên.")
    st.subheader("Thực nghiệm đối soát chính xác")
    st.write("Duyệt tuần tự (vòng lặp lồng nhau – Nested Loop) là cách đối chứng đơn giản: "
             "với mỗi giao dịch ngân hàng, duyệt danh sách doanh nghiệp để tìm mã tương ứng. "
             "Đối soát chính xác của hệ thống dùng Dictionary + Set.")
    st.markdown("| Phương pháp | Độ phức tạp thời gian |\n"
                "|---|---|\n| Vòng lặp lồng nhau | O(n × m) |\n"
                "| Dictionary + Set | O(n + m) trung bình |")
    with st.expander("Giải thích vòng lặp lồng nhau"):
        st.code("for b in bank_valid:\n    for e in enterprise_valid:\n        if b['transaction_id'] == e['transaction_id']:\n            # So sánh các trường còn lại\n            break", language="python")
        st.caption("Ví dụ minh họa cách tìm mã chung; hàm đối chứng đầy đủ là exact_nested_loop trong lõi.")
    # Số đo và tỷ số lấy từ output Cell 34 Notebook Run All (5 lượt mỗi phương pháp).
    # Không đo lại Nested Loop trên cloud, tránh làm chậm trình diễn.
    bench = pd.DataFrame({"Quy mô": [100, 1000, 10000],
        "Nested Loop (ms)": [1.594, 248.385, 9751.010],
        "Dictionary + Set (ms)": [0.169, 5.281, 25.680],
        "Nhanh hơn (lần)": [9.426, 47.034, 379.714]})
    st.dataframe(bench, hide_index=True, width="stretch")
    fig = go.Figure()
    labels = [fmt(n) for n in bench["Quy mô"]]
    for name, color in [("Nested Loop (ms)", RED), ("Dictionary + Set (ms)", BLUE)]:
        fig.add_trace(go.Scatter(x=labels, y=bench[name], name=name, mode="lines+markers",
                                 line=dict(color=color, width=3), marker=dict(size=9),
                                 hovertemplate="%{x}: %{y:.3f} ms<extra>" + name + "</extra>"))
    fig.update_yaxes(type="log", title="Thời gian trung bình (ms, thang log)", gridcolor="#E6ECF3")
    fig.update_xaxes(title="Quy mô giao dịch gốc", type="category")
    # Giữ chú giải ngay trên biểu đồ vì màu đại diện hai thuật toán khác nhau.
    fig.update_layout(font=dict(family="Arial", color=NAVY), height=330,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=12, r=15, t=40, b=12),
                      legend=dict(orientation="h", y=1.15, x=0))
    st.plotly_chart(fig, width="stretch", theme=None, key="benchmark",
                    config={"displaylogo": False, "scrollZoom": False})
    st.caption("Số liệu lưu từ Notebook Run All, trung bình 5 lượt; hai phương pháp có kết quả tương đương. "
               "Không đo trên máy chủ web. n, m là số giao dịch hợp lệ của hai nguồn; "
               "Big-O trên chỉ áp dụng cho Exact Matching, không phải toàn bộ pipeline.")


# 9. Xuất đúng báo cáo của lần chạy hiện tại (không xuất bản dữ liệu đã định dạng).
elif page == "Xuất báo cáo":
    filename = f"bao_cao_size_{active}.csv"
    # Mỗi phiên dùng thư mục tạm riêng, không ghi đè khi nhiều người truy cập.
    with TemporaryDirectory() as tmp:
        path = tt.export_csv(rows, Path(tmp) / filename)
        content = Path(path).read_bytes()
    st.write(f"**{filename}**")
    cols = st.columns(3)
    cols[0].metric("Dòng báo cáo", fmt(len(rows)))
    cols[1].metric("Số cột chuẩn", len(tt.RESULT_FIELDS))
    cols[2].metric("Dung lượng", f"{len(content) / 1024:.1f} KB")
    st.download_button("Tải báo cáo CSV", content, filename, "text/csv",
                       type="primary", key="download_csv")
    st.caption("Giữ nguyên 12 tên trường và giá trị gốc, mã hóa UTF-8-SIG. "
               "Tải toàn bộ kết quả, không phụ thuộc bộ lọc ở trang khác.")
    st.subheader("Xem trước 10 dòng")
    show_table(rows[:10], result=True)

st.divider()
st.caption("ReconcilePro · BAF713 · Nhóm 6 | Dữ liệu mô phỏng phục vụ học tập")
