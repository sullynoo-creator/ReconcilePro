from pathlib import Path
import pandas as pd
import streamlit as st
import thuat_toan as tt

st.set_page_config(page_title='ReconcilePro', page_icon='🏦', layout='wide')
st.title('ReconcilePro')
st.caption('Đối soát giao dịch ngân hàng đa cấp độ | HUB · BAF713 · Nhóm 6')
SIZES = (100, 1000, 10000)
STATUSES = ['MATCHED','WITHIN_TOLERANCE','DISCREPANCY','REVIEW_REQUIRED','ONLY_BANK','ONLY_ENTERPRISE','DUPLICATE','INVALID']
size = st.sidebar.selectbox('Quy mô giao dịch gốc', SIZES)
st.sidebar.caption('Dữ liệu mô phỏng · Seed = 42')
# Chỉ chạy lõi thuật toán khi người dùng yêu cầu.
if st.sidebar.button('Chạy đối soát', type='primary'):
    try:
        with st.spinner('Đang đối soát...'):
            bank, enterprise, _ = tt.generate_data(size, seed=42)
            pipeline = tt.run_pipeline_from_rows(bank, enterprise)
            st.session_state['run'] = (size, pipeline)
        st.success('Đối soát hoàn tất.')
    except Exception as exc:
        st.error(f'Không thể đối soát: {exc}')
if 'run' not in st.session_state:
    st.info('Chọn quy mô và nhấn Chạy đối soát.')
    st.stop()
active, p = st.session_state['run']
if active != size:
    st.warning('Quy mô đã thay đổi. Nhấn Chạy đối soát để cập nhật.')
st.write(f'Đang hiển thị {active:,} giao dịch gốc')
rows = p['results']; stats = p['statistics']
df = pd.DataFrame(rows, columns=tt.RESULT_FIELDS)
# Chuyển cột hỗn hợp sang chuỗi để hiển thị ổn định; không đổi dữ liệu gốc.
def show(rows):
    table = pd.DataFrame(rows)
    for col in table.select_dtypes(include=['object']).columns:
        table[col] = table[col].map(lambda v: '' if v is None else str(v))
    st.dataframe(table, hide_index=True, use_container_width=True)

a,b,c,d,e,f = st.tabs(['Tổng quan','Kết quả đối soát','Top-K sai lệch','Tra cứu','CTDL & Giải thuật','Xuất báo cáo'])
with a:
    labels = [('Tổng tiền ngân hàng','total_bank'),('Tổng tiền doanh nghiệp','total_enterprise'),('Chênh lệch ròng','net_discrepancy'),('Sai lệch tuyệt đối','absolute_discrepancy'),('Sai lệch ngoài ngưỡng','discrepancy_outside_tolerance'),('Tỷ lệ khớp hoàn toàn','matching_rate')]
    cols = st.columns(3)
    for i,(label,key) in enumerate(labels):
        v = stats[key]
        cols[i%3].metric(label, 'Không xác định' if v is None else (f'{v:.2f}%' if key=='matching_rate' else f'{v:,.0f} đ'))
    counts = df['result_status'].value_counts().reindex(STATUSES,fill_value=0)
    st.bar_chart(counts.rename('Số dòng'))
    st.caption('Biểu đồ đếm dòng báo cáo, không phải số giao dịch gốc.')
    show([p['bank']['summary'],p['enterprise']['summary']])
with b:
    status = st.selectbox('Trạng thái',['Tất cả']+STATUSES)
    filtered = rows if status=='Tất cả' else tt.filter_by_status(rows,status)
    st.write(f'{len(filtered):,} dòng'); show(filtered)
with c:
    k = st.number_input('Số giao dịch ưu tiên',1,100,5)
    st.write('Heap Top-K'); show(tt.get_top_k(tt.extract_discrepancies(rows),int(k)))
    with st.expander('Danh sách Merge Sort'):
        show(p['discrepancies'])
with d:
    code = st.text_input('Mã giao dịch',placeholder='GD00001')
    if st.button('Tìm kiếm'):
        if not code.strip(): st.warning('Vui lòng nhập mã.')
        else:
            found = tt.search_transaction(rows,code)
            if found: show(found)
            else: st.warning('Không tìm thấy giao dịch.')
with e:
    st.subheader('Minh họa cấu trúc dữ liệu trên dữ liệu đã tiền xử lý')
    # Các chỉ mục dưới đây chỉ dùng để minh họa, không thay thế thuật toán lõi.
    bi = {r['transaction_id']:r for r in p['bank']['valid']}
    ei = {r['transaction_id']:r for r in p['enterprise']['valid']}
    bs, es = set(bi), set(ei)
    st.write('Dictionary: mã giao dịch → bản ghi. List: danh sách bản ghi.')
    show(list(bi.values())[:5])
    st.write('Set: giao và hiệu tập mã hợp lệ (không đồng nghĩa khớp hoàn toàn).')
    st.bar_chart(pd.Series({'Chung mã':len(bs & es),'Chỉ mã NH':len(bs-es),'Chỉ mã DN':len(es-bs)}))
    st.write('Tuple: khóa ghép; Heap: ưu tiên sai lệch lớn; Merge Sort: sắp xếp danh sách.')
    st.caption('Kết quả benchmark lưu từ Notebook Run All, không phải phép đo trên máy chủ web.')
    bench=pd.DataFrame({'Quy mô':[100,1000,10000],'Nested Loop (ms)':[1.594,248.385,9751.010],'Dict + Set (ms)':[0.169,5.281,25.680]})
    st.dataframe(bench,hide_index=True)
with f:
    # Dùng thư mục tạm riêng để tránh ghi đè giữa các phiên truy cập cloud.
    from tempfile import TemporaryDirectory
    filename=f'bao_cao_size_{active}.csv'
    with TemporaryDirectory() as tmp:
        path=tt.export_csv(rows,Path(tmp)/filename)
        content=Path(path).read_bytes()
    st.write(f'{len(rows):,} dòng · {len(tt.RESULT_FIELDS)} cột')
    st.download_button('Tải báo cáo CSV',content,filename,'text/csv')
