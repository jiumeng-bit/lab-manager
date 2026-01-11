import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# ==========================================
# 1. 极简配置区 (只需修改这里!)
# ==========================================
# 将您的 Google Sheet ID 填在这里
SHEET_ID = "https://docs.google.com/spreadsheets/d/1RfiPQFvz5AS4udm2KOyT1ectxQCBJZkDt0ZzU9kOnz0/edit?usp=sharing"

# ==========================================
# 2. 系统 UI 配置
# ==========================================
st.set_page_config(
    page_title="LabNexus Lite | 课题组看板",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap');
    .stApp { background-color: #F5F7FA; font-family: 'Roboto', sans-serif; }
    [data-testid="stSidebar"] { background-color: #2C3E50; }
    [data-testid="stSidebar"] * { color: #ECF0F1 !important; }
    .academic-card {
        background-color: #FFFFFF;
        padding: 24px;
        border-radius: 8px;
        border-left: 4px solid #3498DB;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    h1, h2, h3 { color: #2C3E50; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. 数据读取引擎 (无需 API Key)
# ==========================================

@st.cache_data(ttl=10) # 缓存10秒，避免频繁请求
def load_data_from_public_sheet():
    """直接通过 Pandas 读取公开的 Google Sheet CSV 导出流"""
    if "请在这里" in SHEET_ID:
        st.error("⚠️ 请先在代码中填入您的 Google Sheet ID")
        return None
        
    base_url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet="
    
    data = {}
    sheets = ["members", "tasks", "research", "achievements", "overview"]
    
    try:
        for name in sheets:
            # 拼接下载链接
            url = base_url + name
            df = pd.read_csv(url)
            
            # 简单的日期格式清洗
            if name == "tasks" and not df.empty and '截止日期' in df.columns:
                df['截止日期'] = pd.to_datetime(df['截止日期'], errors='coerce').dt.strftime('%Y-%m-%d')
            if name == "research" and not df.empty and '日期' in df.columns:
                df['日期'] = pd.to_datetime(df['日期'], errors='coerce').dt.strftime('%Y-%m-%d')
            
            data[name] = df
        return data
    except Exception as e:
        st.error(f"无法读取数据，请检查：\n1. Google Sheet 是否已设置为'知道链接者可见'?\n2. Sheet ID 是否正确?\n3. 工作表名称是否完全一致?\n错误信息: {e}")
        return None

# ==========================================
# 4. 页面展示模块 (只读模式)
# ==========================================

def render_dashboard(data):
    if data['overview'].empty: return
    ov = data['overview'].iloc[0]
    
    st.title("🏛️ 课题组全景概览")
    st.info(f"🔔 **通知**: {ov.get('通知公告', '暂无')}")
    
    achievements = data['achievements']
    total_papers = len(achievements)
    avg_if = achievements['影响因子'].mean() if not achievements.empty and '影响因子' in achievements.columns else 0
    
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown(f'<div class="academic-card"><h3>📚 论文总数</h3><h1>{total_papers}</h1></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="academic-card"><h3>⭐ 平均 IF</h3><h1>{avg_if:.1f}</h1></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="academic-card"><h3>💰 在研经费</h3><h1>{ov.get("在研经费(万)", 0)}w</h1></div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 📊 成果分布")
        if not achievements.empty:
            paper_counts = achievements['姓名'].value_counts().reset_index()
            paper_counts.columns = ['姓名', '篇数']
            fig = px.bar(paper_counts, x='姓名', y='篇数', color='篇数', color_continuous_scale='Blues')
            st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.markdown("### 📌 任务状态")
        if not data['tasks'].empty:
            status_counts = data['tasks']['状态'].value_counts()
            fig2 = px.pie(values=status_counts.values, names=status_counts.index, hole=0.5)
            st.plotly_chart(fig2, use_container_width=True)

def render_tasks(data):
    st.title("📝 导师任务看板")
    st.caption("💡 如需添加或修改任务，请直接编辑 Google Sheet")
    
    tab1, tab2 = st.tabs(["🔄 长期常规任务", "⚡ 临时项目任务"])
    df = data['tasks']
    if df.empty: return

    def show_task_table(dataframe):
        for _, row in dataframe.iterrows():
            color = "#2ECC71" if row['状态'] == '已完成' else "#3498DB"
            st.markdown(f"""
            <div style="background:white; padding:15px; border-radius:6px; border-left:5px solid {color}; margin-bottom:10px; box-shadow:0 1px 2px rgba(0,0,0,0.05);">
                <div style="display:flex; justify-content:space-between;">
                    <div><span style="background:#F0F2F6; padding:2px 8px; font-size:12px;">{row['任务类型']}</span> <b>{row['标题']}</b></div>
                    <div style="text-align:right; font-size:12px;">👤 {row['负责人']} | 📅 {row['截止日期']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab1: show_task_table(df[df['任务属性'] == '长期任务'])
    with tab2: show_task_table(df[df['任务属性'] == '临时任务'])

def render_research(data):
    st.title("🔬 科研进度看板")
    st.caption("💡 数据直接从 Google Sheet 读取，每10秒自动同步")
    
    df = data['research']
    if not df.empty:
        df = df.sort_values('日期', ascending=False)
        for i, row in df.iterrows():
            st.markdown(f"""
            <div class="academic-card">
                <b>📌 {row['课题名称']}</b> <span style="font-size:12px; color:#888;">({row['姓名']})</span>
                <p>🗓️ {row['日期']} | 🧪 {row['下周具体安排']}</p>
                <p style="color:#27AE60;">🎯 预期: {row['预期结果']}</p>
            </div>
            """, unsafe_allow_html=True)

def render_achievements(data):
    st.title("🏆 成果列表")
    st.dataframe(data['achievements'], use_container_width=True, hide_index=True)

# ==========================================
# 5. 主程序入口
# ==========================================
def main():
    data = load_data_from_public_sheet()
    if not data: st.stop()

    with st.sidebar:
        st.title("LabNexus Lite")
        st.caption("极简云端版")
        menu = st.radio("导航", ["全景总览", "导师任务", "科研进度", "成果统计"], label_visibility="collapsed")
        st.markdown("---")
        if st.button("🔄 刷新数据"):
            st.cache_data.clear()
            st.rerun()
        st.markdown(f"[📂 打开 Google Sheet 编辑数据](https://docs.google.com/spreadsheets/d/{SHEET_ID})")

    if menu == "全景总览": render_dashboard(data)
    elif menu == "导师任务": render_tasks(data)
    elif menu == "科研进度": render_research(data)
    elif menu == "成果统计": render_achievements(data)

if __name__ == "__main__":
    main()