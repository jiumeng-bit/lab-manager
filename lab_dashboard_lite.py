import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. 配置区 (只需填一次 Sheet ID)
# ==========================================
# 请替换为您的 Google Sheet ID
SHEET_ID = "1RfiPQFvz5AS4udm2KOyT1ectxQCBJZkDt0ZzU9kOnz0" 

# ==========================================
# 2. 系统 UI
# ==========================================
st.set_page_config(
    page_title="LabNexus Dynamic | 动态看板",
    page_icon="♾️",
    layout="wide"
)

st.markdown("""
<style>
    /* 简单的学术风格 */
    .stApp { background-color: #F8F9FA; }
    .css-1d391kg { padding-top: 2rem; }
    h1, h2, h3 { color: #2C3E50; }
    .dynamic-card {
        background: white; padding: 20px; border-radius: 10px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05); margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. 动态数据读取引擎
# ==========================================
@st.cache_data(ttl=10)
def load_data(sheet_name):
    if "请在这里" in SHEET_ID:
        st.error("⚠️ 请先在代码中填入您的 Google Sheet ID")
        return pd.DataFrame()
        
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={sheet_name}"
    try:
        # 直接读取，不预设任何列名
        df = pd.read_csv(url)
        # 自动清洗：删除全空的列或行
        df.dropna(how='all', axis=1, inplace=True) 
        return df
    except Exception as e:
        st.error(f"无法读取工作表 '{sheet_name}': {e}")
        return pd.DataFrame()

# ==========================================
# 4. 通用渲染函数 (核心魔法✨)
# ==========================================

def render_dynamic_sheet(sheet_name, title, icon):
    """
    这个函数不知道表格里有什么列，
    它会自动把所有列展示出来，并提供通用的筛选和绘图功能。
    """
    st.title(f"{icon} {title}")
    
    # 1. 读取数据
    df = load_data(sheet_name)
    if df.empty:
        st.warning("暂无数据或读取失败")
        return

    # 2. 顶部工具栏：搜索与筛选
    with st.expander("🔍 筛选与绘图工具 (点击展开)", expanded=False):
        c1, c2 = st.columns(2)
        
        # 通用搜索：在所有列中搜索
        search_term = c1.text_input(f"在 {title} 中搜索...", "")
        if search_term:
            # 只要任意一列包含搜索词，就保留该行
            mask = df.astype(str).apply(lambda x: x.str.contains(search_term, case=False, na=False)).any(axis=1)
            df = df[mask]
        
        # 动态绘图：让用户选择用哪一列画图
        st.markdown("##### 📊 快速分析")
        col_options = df.columns.tolist()
        
        if len(col_options) >= 1:
            ac1, ac2, ac3 = st.columns(3)
            # 用户自己选：X轴是谁？Y轴是谁？
            x_axis = ac1.selectbox("选择分类列 (X轴)", col_options, index=0, key=f"x_{sheet_name}")
            chart_type = ac2.selectbox("图表类型", ["饼图 (计数)", "柱状图 (计数)", "柱状图 (求和)"], key=f"type_{sheet_name}")
            
            if "饼图" in chart_type:
                fig = px.pie(df, names=x_axis, title=f"按 {x_axis} 分布")
                st.plotly_chart(fig, use_container_width=True)
            elif "计数" in chart_type:
                fig = px.bar(df, x=x_axis, title=f"按 {x_axis} 统计数量")
                st.plotly_chart(fig, use_container_width=True)
            elif "求和" in chart_type:
                # 如果是求和，需要选一个数值列
                numeric_cols = df.select_dtypes(include=['float', 'int']).columns.tolist()
                if numeric_cols:
                    y_axis = ac3.selectbox("选择数值列 (Y轴)", numeric_cols, key=f"y_{sheet_name}")
                    fig = px.bar(df, x=x_axis, y=y_axis, title=f"{x_axis} vs {y_axis}")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    ac3.info("当前表格没有数值列，无法求和")

    # 3. 数据展示 (使用 Streamlit 原生表格，它自动适应所有列)
    st.markdown(f"### 📋 详细数据 ({len(df)} 条)")
    st.dataframe(
        df, 
        use_container_width=True, 
        hide_index=True,
        height=500 # 固定高度，内容滚动
    )

def render_overview_dynamic():
    """动态总览：自动把 overview 表的第一行变成指标卡片"""
    st.title("🏛️ 全景总览")
    df = load_data("overview")
    if df.empty: return
    
    # 提取第一行数据
    row = df.iloc[0]
    cols = df.columns.tolist()
    
    # 自动通知：如果有名为“通知”或“公告”的列
    notice_col = next((c for c in cols if "通知" in c or "公告" in c), None)
    if notice_col:
        st.info(f"🔔 {row[notice_col]}")
    
    st.markdown("---")
    
    # 自动把剩下的列变成指标卡
    # 每行显示 4 个指标
    metrics = [c for c in cols if c != notice_col]
    
    # 分块显示
    for i in range(0, len(metrics), 4):
        columns = st.columns(4)
        for j, col_name in enumerate(metrics[i:i+4]):
            val = row[col_name]
            with columns[j]:
                st.markdown(f"""
                <div class="dynamic-card" style="text-align:center;">
                    <h4 style="color:#7F8C8D; margin:0; font-size:14px;">{col_name}</h4>
                    <h2 style="color:#2C3E50; margin:5px 0;">{val}</h2>
                </div>
                """, unsafe_allow_html=True)

# ==========================================
# 5. 主程序
# ==========================================
def main():
    with st.sidebar:
        st.title("LabNexus Dynamic")
        st.caption("通用数据看板")
        
        # 动态导航：这里定义你想展示哪些Sheet
        # 你可以在 Google Sheet 里随便加新的 Sheet，然后在这里把名字加上就行
        menu = st.radio(
            "选择工作表", 
            ["全景总览", "tasks", "research", "achievements", "members"], 
            # 也可以把 Sheet 名字映射成中文
            format_func=lambda x: {
                "tasks": "导师任务",
                "research": "科研进度",
                "achievements": "成果统计",
                "members": "成员列表"
            }.get(x, x)
        )
        
        st.markdown("---")
        if st.button("🔄 刷新"):
            st.cache_data.clear()
            st.rerun()
        st.markdown(f"[📂 编辑 Google Sheet](https://docs.google.com/spreadsheets/d/{SHEET_ID})")

    if menu == "全景总览":
        render_overview_dynamic()
    else:
        # 这里是关键：不管选哪个菜单，都调用的同一个通用函数
        title_map = {"tasks": "导师任务", "research": "科研进度", "achievements": "成果统计", "members": "成员列表"}
        render_dynamic_sheet(menu, title_map.get(menu, menu), "📂")

if __name__ == "__main__":
    main()