from pathlib import Path
import pandas as pd
import streamlit as st
import thuat_toan as tt

st.set_page_config(page_title='ReconcilePro', page_icon='🏦', layout='wide')
st.markdown("""<style>
.stApp {background:#F5F7FA;}
[data-testid="stMetric"] {background:white;border:1px solid #DCE5F0;border-radius:12px;padding:16px;min-height:125px;}
[data-testid="stMetricValue"] {font-size:clamp(18px,2vw,28px);color:#17365D;}
.rp-header {background:#17365D;color:white;padding:16px;border-radius:14px;margin-bottom:12px;}
.rp-header h1 {color:white;margin:0;padding:0;}
</style><div class="rp-header"><h1>ReconcilePro · V2.1</h1><p> BANKING RECONCILIATION SYSTEM</p><small>HUB · BAF713 · NHÓM 6</small></div>""", unsafe_allow_html=True)
st.sidebar.header('Điều khiển đối soát')
SIZES = (100, 1000, 10000)
STATUSES = ['MATCHED','WITHIN_TOLERANCE','DISCREPANCY','REVIEW_REQUIRED','ONLY_BANK','ONLY_ENTERPRISE','DUPLICATE','INVALID']
VI = dict(zip(STATUSES, ['Khớp hoàn toàn','Trong ngưỡng','Ngoài ngưỡng','Cần xác minh','Chỉ có ở ngân hàng','Chỉ có ở doanh nghiệp','Trùng lặp','Không hợp lệ']))
COLORS = dict(zip(STATUSES,['#24578E','#57958B','#B52032','#D9A441','#829AB5','#829AB5','#9CA3AF','#B52032']))
HEADERS = dict(zip(tt.RESULT_FIELDS,['Mã GD ngân hàng','Mã GD doanh nghiệp','Tiền ngân hàng','Tiền doanh nghiệp','Chênh lệch','Sai lệch tuyệt đối','Lệch thời gian','Trạng thái','Lý do','Điểm tương đồng','Ứng viên','Nguồn']))
HEADERS.update({'source':'Nguồn','source_name':'Nguồn','total_raw':'Tổng bản ghi','valid_count':'Hợp lệ','duplicate_count':'Trùng lặp','invalid_count':'Không hợp lệ','transaction_id':'Mã giao dịch','account_id':'Mã tài khoản','amount':'Số tiền (VNĐ)','transaction_date':'Ngày giao dịch','transaction_time':'Giờ giao dịch','status':'Trạng thái giao dịch'})
for field in ('bank_amount','enterprise_amount','amount_difference','absolute_difference'):
    HEADERS[field] += ' (VNĐ)'
HEADERS['time_difference'] += ' (giây)'
def fmt(v):
    try:
        return f'{float(v):,.0f}'.replace(',', '.')
    except (ValueError, TypeError, OverflowError):
        return str(v)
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
    for col in ('bank_amount','enterprise_amount','amount_difference','absolute_difference','amount'):
        if col in table:
            table[col] = table[col].map(lambda v: '' if pd.isna(v) else fmt(v))
    if 'result_status' in table:
        table['result_status'] = table['result_status'].map(lambda v: f'{VI.get(v,v)} ({v})')
    for col in table.select_dtypes(include=['object']).columns:
        table[col] = table[col].map(lambda v: '' if v is None else str(v))
    table = table.rename(columns=HEADERS)
    if 'Trạng thái' in table:
        def shade(v):
            code = str(v).rsplit('(',1)[-1].rstrip(')')
            return f'color: {COLORS.get(code,"#17365D")}; font-weight: bold'
        table = table.style.applymap(shade, subset=['Trạng thái'])
    st.dataframe(table, hide_index=True, use_container_width=True)

a,b,c,d,e,f = st.tabs(['Tổng quan','Kết quả đối soát','Top-K sai lệch','Tra cứu','CTDL & Giải thuật','Xuất báo cáo'])
with a:
    labels = [('Tổng tiền ngân hàng','total_bank'),('Tổng tiền doanh nghiệp','total_enterprise'),('Chênh lệch ròng','net_discrepancy'),('Sai lệch tuyệt đối','absolute_discrepancy'),('Sai lệch ngoài ngưỡng','discrepancy_outside_tolerance'),('Tỷ lệ khớp hoàn toàn','matching_rate')]
    cols = st.columns(3)
    for i,(label,key) in enumerate(labels):
        v = stats[key]
        cols[i%3].metric(label, 'Không xác định' if v is None else (f'{v:.2f}%'.replace('.', ',') if key=='matching_rate' else f'{fmt(v)} đ'))
    counts = df['result_status'].value_counts().reindex(STATUSES,fill_value=0)
    st.subheader('Phân bố kết quả đối soát')
    import html
    bars = []
    for status, count in counts.items():
        width = 100 * int(count) / max(1, int(counts.max()))
        bars.append(f'<div style="margin:10px 0"><span>{html.escape(VI[status])} · {status}</span><b style="float:right">{int(count):,}</b><div style="background:#E4EAF2;height:12px;border-radius:6px"><div style="width:{width}%;background:{COLORS[status]};height:12px;border-radius:6px"></div></div></div>')
    st.markdown('<div style="background:white;padding:18px;border-radius:12px">'+''.join(bars)+'</div>', unsafe_allow_html=True)
    st.caption('Độ dài thanh tính theo nhóm lớn nhất; số đếm là dòng báo cáo, không phải giao dịch gốc.')
    st.write(f'Tổng số dòng báo cáo: **{len(rows):,}**')
    with st.expander('Giải thích chỉ tiêu tài chính'):
        st.write('Tỷ lệ khớp = số MATCHED / số bản ghi ngân hàng hợp lệ × 100%. Chênh lệch ròng = tổng tiền ngân hàng trừ tổng tiền doanh nghiệp. Sai lệch tuyệt đối chỉ tính các cặp có sai lệch định lượng, không bao gồm toàn bộ giá trị chưa có cặp xác nhận.')
    st.subheader('Chất lượng dữ liệu đầu vào')
    st.caption('Số bản ghi trước và sau tiền xử lý theo từng nguồn.')
    show([dict(p['bank']['summary'], source='Ngân hàng'),dict(p['enterprise']['summary'], source='Doanh nghiệp')])
with b:
    status = st.selectbox('Trạng thái',['Tất cả']+STATUSES, format_func=lambda x: x if x=='Tất cả' else f'{VI[x]} ({x})')
    filtered = rows if status=='Tất cả' else tt.filter_by_status(rows,status)
    st.write(f'{len(filtered):,} dòng'); show(filtered)
with c:
    k = st.number_input('Số giao dịch ưu tiên',1,100,5)
    st.subheader('Heap Top-K · Ưu tiên sai lệch lớn')
    top = tt.get_top_k(tt.extract_discrepancies(rows),int(k))
    if top:
        chart = pd.DataFrame(top)
        chart['Giao dịch'] = [f"{i+1}. {r.get('bank_id') or r.get('enterprise_id')}" for i,r in enumerate(top)]
        for i,r in enumerate(top):
            val=r['absolute_difference']
            st.write(f"**{i+1}. {r.get('bank_id') or r.get('enterprise_id')} — {fmt(val)} VNĐ**")
            st.progress(float(val / max(1, max(x['absolute_difference'] for x in top))))
    show(top)
    st.caption('Min-Heap giữ tối đa K phần tử; khi đồng hạng ưu tiên thứ tự đầu vào. Thứ tự đầu vào có thể khác giữa các lần chạy. Bảng dưới là kết quả Merge Sort của lõi.')
    with st.expander('Danh sách Merge Sort'):
        show(p['discrepancies'])
with d:
    code = st.text_input('Mã giao dịch',placeholder='GD00001')
    if st.button('Tìm kiếm'):
        if not code.strip(): st.warning('Vui lòng nhập mã.')
        else:
            found = tt.search_transaction(rows,code)
            if found:
                st.success(f'Tìm thấy {len(found)} dòng.')
                for r in found[:5]:
                    st.markdown(f"**{r.get('bank_id') or r.get('enterprise_id')}** · {VI.get(r['result_status'],r['result_status'])}")
                    cols=st.columns(2)
                    for col,key,label in zip(cols,['bank_amount','enterprise_amount'],['Ngân hàng','Doanh nghiệp']):
                        v=r.get(key)
                        col.metric(label,'—' if v is None else fmt(v)+' đ')
                show(found)
            else: st.warning('Không tìm thấy giao dịch.')
with e:
    st.subheader('Minh họa cấu trúc dữ liệu trên dữ liệu đã tiền xử lý')
    # Các chỉ mục dưới đây chỉ dùng để minh họa, không thay thế thuật toán lõi.
    bi = {r['transaction_id']:r for r in p['bank']['valid']}
    ei = {r['transaction_id']:r for r in p['enterprise']['valid']}
    bs, es = set(bi), set(ei)
    st.markdown('### 1. Dictionary và List')
    st.write('Dictionary: mã giao dịch → bản ghi, tra cứu khóa trung bình O(1). List lưu danh sách bản ghi; duyệt O(n).')
    if bi:
        key=next(iter(bi))
        st.code(f'bank_index[{key!r}] → {bi[key]!r}',language='python')
    show(list(bi.values())[:5])
    st.markdown('### 2. Set')
    st.write('Set: giao và hiệu tập mã hợp lệ (không đồng nghĩa khớp hoàn toàn).')
    for col,(label,value) in zip(st.columns(3), [('Chung mã',len(bs & es)),('Chỉ mã NH',len(bs-es)),('Chỉ mã DN',len(es-bs))]):
        col.metric(label,fmt(value))
    st.bar_chart(pd.Series({'Chung mã':len(bs & es),'Chỉ mã NH':len(bs-es),'Chỉ mã DN':len(es-bs)}))
    st.markdown('### 3. Tuple — khóa ghép')
    if ei:
        sample=next(iter(ei.values()))
        st.code(repr((sample['account_id'],sample['status'])),language='python')
    st.write('Ví dụ khóa nhóm (tài khoản, trạng thái) trong đối soát thông minh; tùy chế độ có thể chỉ dùng tài khoản.')
    st.markdown('### 4. Min-Heap và Merge Sort')
    st.code('Ứng viên → Heap chưa đầy: thêm\nHeap đã đầy: so với phần tử nhỏ nhất\nNếu ưu tiên cao hơn: thay gốc\nCuối cùng: sắp xếp K phần tử giảm dần',language=None)
    st.write('Heap: O(r log K + K log K) thời gian, O(K) bộ nhớ phụ với K ≥ 2; K = 1 duyệt O(r). Merge Sort: O(r log r) thời gian, O(r) bộ nhớ phụ. r là số ứng viên sai lệch.')
    st.markdown('### 5. Benchmark đối soát chính xác')
    st.write('Nested Loop: O(n × m); Dictionary + Set: O(n + m) trung bình. Không phải độ phức tạp toàn bộ pipeline.')
    st.caption('Kết quả benchmark lưu từ Notebook Run All, không phải phép đo trên máy chủ web.')
    bench=pd.DataFrame({'Quy mô':[100,1000,10000],'Nested Loop (ms)':[1.594,248.385,9751.010],'Dict + Set (ms)':[0.169,5.281,25.680]})
    bench['Tỷ số tốc độ'] = (bench['Nested Loop (ms)']/bench['Dict + Set (ms)']).round(2)
    st.dataframe(bench,hide_index=True)
    for col,(_,r) in zip(st.columns(3),bench.iterrows()):
        col.metric(f"{fmt(r['Quy mô'])} giao dịch",f"{r['Tỷ số tốc độ']:.2f}×".replace('.',','))
    st.bar_chart(bench.set_index('Quy mô')['Tỷ số tốc độ'])
with f:
    # Dùng thư mục tạm riêng để tránh ghi đè giữa các phiên truy cập cloud.
    from tempfile import TemporaryDirectory
    filename=f'bao_cao_size_{active}.csv'
    with TemporaryDirectory() as tmp:
        path=tt.export_csv(rows,Path(tmp)/filename)
        content=Path(path).read_bytes()
    st.write(f'**{filename}** · {fmt(len(rows))} dòng · {len(tt.RESULT_FIELDS)} cột · {fmt(len(content))} byte')
    st.caption('CSV giữ nguyên tên trường và giá trị gốc; bảng xem trước chỉ định dạng để đọc.')
    st.subheader('Xem trước báo cáo')
    show(rows[:10])
    st.download_button('Tải báo cáo CSV',content,filename,'text/csv',type='primary')
st.divider()
st.caption('ReconcilePro V2.1 · Dữ liệu mô phỏng phục vụ học tập')
