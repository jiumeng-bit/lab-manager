import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from datetime import datetime, timedelta

# ==========================================
# 1. 系统配置与学术风格 UI (Academic Blue & Grey)
# ==========================================
st.set_page_config(
    page_title="LabNexus Scholar | 课题组学术管理系统",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS：专业学术风格
st.markdown("""
<style>
    /* 引入字体：Roboto/Helvetica */
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap');
    
    .stApp {
        background-color: #F5F7FA; /* 浅灰底色 */
        font-family: 'Roboto', sans-serif;
    }
    
    /* 侧边栏 */
    [data-testid="stSidebar"] {
        background-color: #2C3E50; /* 深蓝灰学术风 */
    }
    [data-testid="stSidebar"] * {
        color: #ECF0F1 !important;
    }
    
    /* 卡片样式 */
    .academic-card {
        background-color: #FFFFFF;
        padding: 24px;
        border-radius: 8px; /* 圆角改小，更硬朗 */
        border-left: 4px solid #3498DB; /* 强调色：学术蓝 */
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    
    /* 标题样式 */
    h1, h2, h3 {
        color: #2C3E50;
        font-weight: 700;
        letter-spacing: 0.5px;
    }
    
    /* 按钮样式 */
    .stButton>button {
        background-color: #34495E;
        color: white;
        border-radius: 4px;
        border: none;
        padding: 8px 16px;
        font-weight: 500;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #2980B9;
    }
    
    /* 表单区域背景 */
    [data-testid="stForm"] {
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 8px;
        border: 1px solid #E0E0E0;
    }
</style>
""", unsafe_allow_html=True)

DATA_FILE = "lab_data.xlsx"

# ==========================================
# 2. 数据引擎 (适应新 Excel 结构)
# ==========================================

def generate_template():
    """生成适应新需求的 Excel 模版"""
    with pd.ExcelWriter(DATA_FILE, engine='openpyxl') as writer:
        # 1. 成员库 (精简，用于下拉菜单)
        pd.DataFrame({
            "姓名": ["张三", "李四", "王五", "导师"],
            "身份": ["博士生", "硕士生", "博士后", "PI"]
        }).to_excel(writer, sheet_name='members', index=False)

        # 2. 导师任务 (增加任务属性：长期/临时)
        pd.DataFrame({
            "任务属性": ["长期任务", "长期任务", "临时任务", "临时任务"],
            "任务类型": ["邮箱管理", "伦理审查", "学术会议PPT", "课题申报"],
            "标题": ["公共邮箱每日清理", "皮肤癌伦理年度审查", "SID大会汇报PPT", "国自然面上项目提交"],
            "截止日期": [(datetime.now() + timedelta(days=365)).date(), (datetime.now() + timedelta(days=30)).date(), (datetime.now() + timedelta(days=10)).date(), (datetime.now() + timedelta(days=5)).date()],
            "状态": ["进行中", "进行中", "未开始", "审核中"],
            "负责人": ["张三", "王五", "李四", "导师"]
        }).to_excel(writer, sheet_name='tasks', index=False)

        # 3. 科研进度 (结构大改：下周安排、预期结果)
        pd.DataFrame({
            "姓名": ["张三", "王五"],
            "课题名称": ["黑色素瘤免疫图谱", "银屑病药物筛选"],
            "下周具体安排": ["进行流式细胞分选，提取T细胞RNA", "给药组小鼠处死取材，做切片染色"],
            "预期结果": ["获得高质量单细胞悬液", "观察到炎症因子表达下降"],
            "日期": [(datetime.now() + timedelta(days=2)).date(), (datetime.now() + timedelta(days=5)).date()]
        }).to_excel(writer, sheet_name='research', index=False)

        # 4. 成果统计 (结构大改：论文详细列表)
        pd.DataFrame({
            "姓名": ["张三", "李四"],
            "论文名称": ["Single-cell landscape of melanoma...", "Novel therapy for vitiligo..."],
            "期刊": ["Nature Communications", "JID"],
            "中科院分区": ["一区", "一区"],
            "影响因子": [16.6, 6.3],
            "论文链接": ["https://doi.org/...", "https://doi.org/..."]
        }).to_excel(writer, sheet_name='achievements', index=False)

        # 5. 总览数据
        pd.DataFrame({
            "本年HighPaper": [3],
            "在研经费(万)": [245],
            "通知公告": ["下周三下午2点组会，请带好原始数据记录本。"]
        }).to_excel(writer, sheet_name='overview', index=False)
    
    return True

@st.cache_data(ttl=3)
def load_all_data():
    if not os.path.exists(DATA_FILE): return None
    try:
        xls = pd.ExcelFile(DATA_FILE)
        data = {
            "members": pd.read_excel(xls, "members"),
            "tasks": pd.read_excel(xls, "tasks"),
            "research": pd.read_excel(xls, "research"),
            "achievements": pd.read_excel(xls, "achievements"),
            "overview": pd.read_excel(xls, "overview")
        }
        # 日期格式化
        if not data['tasks'].empty:
            data['tasks']['截止日期'] = pd.to_datetime(data['tasks']['截止日期'], errors='coerce').dt.strftime('%Y-%m-%d')
        if not data['research'].empty:
            data['research']['日期'] = pd.to_datetime(data['research']['日期'], errors='coerce').dt.strftime('%Y-%m-%d')
        return data
    except Exception as e:
        st.error(f"读取数据失败: {e}")
        return None

def save_data_append(sheet_name, new_row_df):
    """通用数据追加函数"""
    try:
        all_data = load_all_data()
        existing_df = pd.read_excel(DATA_FILE, sheet_name=sheet_name)
        updated_df = pd.concat([existing_df, new_row_df], ignore_index=True)
        all_data[sheet_name] = updated_df
        
        with pd.ExcelWriter(DATA_FILE, engine='openpyxl') as writer:
            for name, df in all_data.items():
                df.to_excel(writer, sheet_name=name, index=False)
        st.toast("数据提交成功", icon="✅")
        st.cache_data.clear()
        return True
    except Exception as e:
        st.error(f"保存失败: {e}，请关闭 Excel 文件")
        return False

# ==========================================
# 3. 页面功能模块
# ==========================================

def render_dashboard(data):
    ov = data['overview'].iloc[0]
    st.title("🏛️ 课题组介绍")
    st.markdown("---")
    
    # 顶部通知
    st.info(f"🔔 **通知**: {ov['通知公告']}")
    
    # 学术指标卡片
    c1, c2, c3 = st.columns(3)
    achievements = data['achievements']
    total_papers = len(achievements)
    avg_if = achievements['影响因子'].mean() if not achievements.empty else 0
    
    with c1:
        st.markdown(f'<div class="academic-card"><h3>📚 发表论文总数</h3><h1>{total_papers} <span style="font-size:16px;color:#7f8c8d">篇</span></h1></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="academic-card"><h3>⭐ 平均影响因子 (IF)</h3><h1>{avg_if:.1f}</h1></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="academic-card"><h3>💰 在研经费</h3><h1>{ov["在研经费(万)"]} <span style="font-size:16px;color:#7f8c8d">万</span></h1></div>', unsafe_allow_html=True)

    # 图表分析
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 📊 成员发表成果分布")
        if not achievements.empty:
            # 统计每个人发表数量
            paper_counts = achievements['姓名'].value_counts().reset_index()
            paper_counts.columns = ['姓名', '篇数']
            fig = px.bar(paper_counts, x='姓名', y='篇数', color='篇数', color_continuous_scale='Blues')
            fig.update_layout(plot_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.write("暂无论文数据")

    with col2:
        st.markdown("### 📌 待办任务概况")
        tasks = data['tasks']
        status_counts = tasks['状态'].value_counts()
        fig2 = px.pie(values=status_counts.values, names=status_counts.index, hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig2, use_container_width=True)

def render_tasks(data):
    st.title("📝 导师任务管理")
    
    # 任务发布区
    with st.expander("➕ 发布新任务", expanded=False):
        with st.form("new_task_form"):
            c1, c2, c3 = st.columns(3)
            t_cat = c1.selectbox("任务属性", ["长期任务", "临时任务"])
            
            # 根据属性提供建议类型 (UI上仅作提示，实际录入由用户定)
            if t_cat == "长期任务":
                type_options = ["邮箱管理", "伦理审查", "实验室安全", "动物房管理", "其他"]
            else:
                type_options = ["学术会议PPT", "课题申报", "课题结题", "财务报销", "临时汇报"]
                
            t_type = c2.selectbox("任务类型", type_options)
            t_owner = c3.selectbox("负责人", data['members']['姓名'].tolist())
            
            t_title = st.text_input("任务标题 (例如：2026国自然申报书初稿)")
            t_date = st.date_input("截止日期")
            
            if st.form_submit_button("发布任务"):
                new_row = pd.DataFrame([{
                    "任务属性": t_cat, "任务类型": t_type, "标题": t_title, 
                    "截止日期": t_date, "状态": "未开始", "负责人": t_owner
                }])
                save_data_append('tasks', new_row)

    st.markdown("---")

    # 任务分栏显示 (长期 vs 临时)
    tab1, tab2 = st.tabs(["🔄 长期常规任务", "⚡ 临时项目任务"])
    
    df = data['tasks']
    
    def show_task_table(dataframe):
        if dataframe.empty:
            st.info("暂无此类任务")
            return
        # 自定义渲染
        for _, row in dataframe.iterrows():
            # 颜色逻辑：过期红，进行蓝，完成绿
            border_color = "#3498DB"
            if row['状态'] == '已完成': border_color = "#2ECC71"
            elif pd.to_datetime(row['截止日期']) < datetime.now(): border_color = "#E74c3C"
            
            st.markdown(f"""
            <div style="background:white; padding:15px; border-radius:6px; border-left:5px solid {border_color}; margin-bottom:10px; box-shadow:0 1px 2px rgba(0,0,0,0.05);">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <span style="background:#F0F2F6; color:#7F8C8D; padding:2px 8px; border-radius:4px; font-size:12px;">{row['任务类型']}</span>
                        <span style="font-weight:bold; color:#2C3E50; margin-left:8px;">{row['标题']}</span>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:13px; color:#34495E;">👤 {row['负责人']}</div>
                        <div style="font-size:12px; color:#7F8C8D;">📅 {row['截止日期']}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab1:
        st.caption("包括：邮箱管理、伦理审查、实验室维护等")
        show_task_table(df[df['任务属性'] == '长期任务'])
        
    with tab2:
        st.caption("包括：学术会议、课题申报、PPT制作等")
        show_task_table(df[df['任务属性'] == '临时任务'])

def render_research(data):
    st.title("🔬 科研进度与计划")
    
    # 1. 提交计划
    st.markdown("#### 📤 提交下周实验计划")
    with st.form("research_plan"):
        c1, c2 = st.columns(2)
        r_name = c1.selectbox("姓名", data['members']['姓名'].tolist())
        r_proj = c2.text_input("课题名称", placeholder="例如：黑色素瘤耐药机制研究")
        
        r_plan = st.text_area("下周具体安排", placeholder="详细列出：实验步骤、样本量、检测方法")
        
        c3, c4 = st.columns(2)
        r_result = c3.text_input("预期结果", placeholder="例如：Western Blot检测到蛋白条带变化")
        r_date = c4.date_input("计划执行日期")
        
        if st.form_submit_button("提交计划"):
            new_row = pd.DataFrame([{
                "姓名": r_name, "课题名称": r_proj, 
                "下周具体安排": r_plan, "预期结果": r_result, "日期": r_date
            }])
            save_data_append('research', new_row)

    st.markdown("---")
    
    # 2. 查看进度
    st.markdown("#### 📅 组内进度看板")
    df = data['research'].sort_values('日期', ascending=False)
    
    for i, row in df.iterrows():
        st.markdown(f"""
        <div class="academic-card">
            <div style="display:flex; justify-content:space-between;">
                <h4 style="margin:0; color:#2C3E50;">📌 {row['课题名称']}</h4>
                <span style="background:#EBF5FB; color:#2980B9; padding:4px 10px; border-radius:15px; font-size:12px;">{row['姓名']}</span>
            </div>
            <hr style="border:0; border-top:1px solid #eee; margin:10px 0;">
            <p><strong>🗓️ 计划日期:</strong> {row['日期']}</p>
            <p><strong>🧪 实验安排:</strong> {row['下周具体安排']}</p>
            <p style="color:#27AE60;"><strong>🎯 预期结果:</strong> {row['预期结果']}</p>
        </div>
        """, unsafe_allow_html=True)

def render_achievements(data):
    st.title("🏆 成果统计 (Publications)")
    
    # 1. 提交成果
    with st.expander("📤 登记新发表论文", expanded=False):
        with st.form("paper_submit"):
            c1, c2 = st.columns(2)
            p_name = c1.selectbox("第一作者", data['members']['姓名'].tolist())
            p_journal = c2.text_input("发表期刊", placeholder="例如：Nature Communications")
            
            p_title = st.text_input("论文名称")
            
            c3, c4, c5 = st.columns(3)
            p_zone = c3.selectbox("中科院分区", ["一区", "二区", "三区", "四区"])
            p_if = c4.number_input("影响因子 (IF)", min_value=0.0, step=0.1)
            p_link = c5.text_input("论文链接 (DOI/URL)")
            
            if st.form_submit_button("登记成果"):
                new_row = pd.DataFrame([{
                    "姓名": p_name, "论文名称": p_title, "期刊": p_journal,
                    "中科院分区": p_zone, "影响因子": p_if, "论文链接": p_link
                }])
                save_data_append('achievements', new_row)
    
    st.markdown("---")
    
    # 2. 成果列表
    df = data['achievements']
    
    # 筛选器
    selected_author = st.multiselect("按作者筛选", df['姓名'].unique())
    if selected_author:
        df = df[df['姓名'].isin(selected_author)]
    
    # 表格展示
    st.dataframe(
        df,
        column_config={
            "论文链接": st.column_config.LinkColumn("链接"),
            "影响因子": st.column_config.NumberColumn("IF", format="%.1f")
        },
        use_container_width=True,
        hide_index=True
    )

def render_admin(data):
    st.title("🛡️ 后台数据管理")
    st.markdown(f"当前数据源: `{DATA_FILE}`")
    
    with open(DATA_FILE, "rb") as file:
        st.download_button(
            label="📥 备份数据 (Download Excel)",
            data=file,
            file_name="lab_data_backup.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    
    st.warning("如需修改成员名单，请下载 Excel 修改 `members` 表单后重新上传覆盖（或直接编辑本地文件）。")

# ==========================================
# 4. 主程序入口
# ==========================================

def main():
    # 首次运行检测
    if not os.path.exists(DATA_FILE):
        st.warning("⚠️ 检测到数据结构变更或首次运行。请点击下方按钮初始化。")
        if st.button("🚀 初始化系统 (生成新版 Excel)"):
            if generate_template():
                st.success("初始化完成！请刷新页面。")
                st.rerun()
        st.stop()

    data = load_all_data()
    if not data: st.stop()

    with st.sidebar:
        st.title("LabNexus Scholar")
        st.caption("v2.1 Academic Edition")
        
        menu = st.radio(
            "导航菜单", 
            ["全景总览", "导师任务", "科研进度", "成果统计", "后台管理"],
            label_visibility="collapsed"
        )
        st.markdown("---")
        if st.button("🔄 刷新数据"):
            st.cache_data.clear()
            st.rerun()

    if menu == "全景总览": render_dashboard(data)
    elif menu == "导师任务": render_tasks(data)
    elif menu == "科研进度": render_research(data)
    elif menu == "成果统计": render_achievements(data)
    elif menu == "后台管理": render_admin(data)

if __name__ == "__main__":
    main()