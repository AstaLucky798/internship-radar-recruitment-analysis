from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from data_cleaning import clean_jobs
from job_matcher import rank_jobs

st.set_page_config(page_title="实习雷达｜招聘数据分析", page_icon="📡", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
.hero {padding: 24px 28px; border-radius: 22px; background: linear-gradient(120deg,#102a43,#1f5f8b 55%,#2a8a8a); color:white; margin-bottom:18px; box-shadow:0 10px 30px rgba(16,42,67,.18)}
.hero h1 {margin:0;font-size:2.15rem}.hero p{margin:.5rem 0 0;color:rgba(255,255,255,.88)}
.card {background:rgba(255,255,255,.72); border:1px solid rgba(120,140,160,.18); padding:16px 18px; border-radius:16px; box-shadow:0 5px 20px rgba(20,50,80,.05)}
.small {font-size:.9rem;color:#5a6773}.badge {display:inline-block;padding:4px 9px;border-radius:999px;background:#e8f3f8;color:#245b75;margin:2px 4px 2px 0;font-size:.82rem}
div[data-testid="stMetric"] {background:white;border:1px solid rgba(120,140,160,.16);padding:14px;border-radius:16px}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    clean_path = ROOT / "data/processed/jobs_clean.csv"
    if not clean_path.exists():
        clean_jobs(ROOT / "data/raw/jobs_raw.csv", clean_path)
    df = pd.read_csv(clean_path)
    return df

df = load_data()

st.markdown("""
<div class="hero">
  <h1>📡 实习雷达 · Internship Radar</h1>
  <p>面向数据分析 / Python / 大数据方向的招聘数据洞察与岗位匹配平台</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("筛选条件")
    city_options = sorted(df["city"].dropna().unique().tolist())
    job_options = sorted(df["job_name"].dropna().unique().tolist())
    selected_cities = st.multiselect("城市", city_options, default=city_options)
    selected_jobs = st.multiselect("岗位", job_options, default=job_options)
    selected_edu = st.multiselect("学历要求", sorted(df["education"].dropna().unique()), default=sorted(df["education"].dropna().unique()))
    salary_range = st.slider("月均薪资范围（元）", 2500, 25000, (3000, 18000), step=500)
    st.caption("当前版本使用项目内置演示数据，可替换为真实公开数据集。")

filtered = df[
    df["city"].isin(selected_cities)
    & df["job_name"].isin(selected_jobs)
    & df["education"].isin(selected_edu)
    & df["salary_avg"].between(*salary_range)
].copy()

if filtered.empty:
    st.warning("当前筛选条件下没有数据，请调整侧边栏筛选项。")
    st.stop()

skill_series = filtered["skills"].fillna("").str.split("、").explode()
skill_series = skill_series[skill_series.ne("")]
top_skills = skill_series.value_counts()

c1,c2,c3,c4 = st.columns(4)
c1.metric("岗位数量", f"{len(filtered):,}")
c2.metric("覆盖城市", filtered["city"].nunique())
c3.metric("平均月薪", f"¥{filtered['salary_avg'].mean():,.0f}")
c4.metric("技能关键词", skill_series.nunique())

ov, sal, skl, mat, dat = st.tabs(["岗位总览","薪资洞察","技能画像","智能匹配","数据说明"])

with ov:
    left, right = st.columns([1.1, 1])
    with left:
        city_count = filtered.groupby("city", as_index=False).size().sort_values("size", ascending=False)
        fig = px.bar(city_count, x="city", y="size", title="各城市岗位数量", labels={"city":"城市","size":"岗位数"})
        fig.update_layout(height=390, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, width="stretch")
    with right:
        job_count = filtered.groupby("job_name", as_index=False).size().sort_values("size", ascending=False)
        fig = px.bar(job_count, y="job_name", x="size", orientation="h", title="岗位类型分布", labels={"job_name":"岗位","size":"岗位数"})
        fig.update_layout(height=390, margin=dict(l=10,r=10,t=55,b=10), yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig, width="stretch")

    a,b = st.columns(2)
    with a:
        edu = filtered.groupby("education", as_index=False).size()
        fig = px.pie(edu, names="education", values="size", hole=.55, title="学历要求")
        fig.update_layout(height=360, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, width="stretch")
    with b:
        ind = filtered.groupby("industry", as_index=False).size().sort_values("size", ascending=False)
        fig = px.treemap(ind, path=["industry"], values="size", title="行业分布")
        fig.update_layout(height=360, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, width="stretch")

with sal:
    a,b = st.columns(2)
    with a:
        city_salary = filtered.groupby("city", as_index=False)["salary_avg"].median().sort_values("salary_avg", ascending=False)
        fig = px.bar(city_salary, x="city", y="salary_avg", title="各城市月薪中位数", labels={"salary_avg":"月薪（元）","city":"城市"})
        fig.update_layout(height=390, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, width="stretch")
    with b:
        fig = px.box(filtered, x="education", y="salary_avg", points=False, title="学历要求与薪资分布", labels={"education":"学历要求","salary_avg":"月薪（元）"})
        fig.update_layout(height=390, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, width="stretch")

    job_salary = filtered.groupby("job_name", as_index=False)["salary_avg"].median().sort_values("salary_avg")
    fig = px.bar(job_salary, y="job_name", x="salary_avg", orientation="h", title="各岗位月薪中位数", labels={"job_name":"岗位","salary_avg":"月薪（元）"})
    fig.update_layout(height=430, margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig, width="stretch")

with skl:
    a,b = st.columns([1.1,1])
    with a:
        top20 = top_skills.head(20).sort_values()
        skill_df = top20.rename_axis("skill").reset_index(name="count")
        fig = px.bar(skill_df, x="count", y="skill", orientation="h", title="高频技能 Top 20", labels={"count":"出现次数","skill":"技能"})
        fig.update_layout(height=560, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, width="stretch")
    with b:
        skill_salary = []
        for skill in top_skills.head(12).index:
            temp = filtered[filtered["skills"].str.contains(skill, regex=False, na=False)]
            skill_salary.append({"skill":skill, "salary":temp["salary_avg"].median(), "jobs":len(temp)})
        ss = pd.DataFrame(skill_salary).sort_values("salary", ascending=False)
        fig = px.scatter(ss, x="jobs", y="salary", size="jobs", text="skill", title="热门技能：需求量与薪资", labels={"jobs":"相关岗位数","salary":"月薪中位数（元）"})
        fig.update_traces(textposition="top center")
        fig.update_layout(height=560, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, width="stretch")

    st.markdown("#### 数据洞察")
    top3 = "、".join(top_skills.head(3).index.tolist())
    highest_skill = max(skill_salary, key=lambda x:x['salary'])['skill'] if skill_salary else '暂无'
    st.info(f"当前筛选结果中，需求频率最高的三项技能是 **{top3}**；在热门技能样本中，**{highest_skill}** 对应岗位的薪资中位数相对较高。")

with mat:
    st.markdown("### 输入你的求职画像")
    all_skills = sorted(set(skill_series.tolist()))
    m1,m2,m3,m4 = st.columns([1.4,1,1,1])
    with m1:
        user_skills = st.multiselect("我掌握的技能", all_skills, default=[x for x in ["Python","SQL","Excel"] if x in all_skills])
    with m2:
        preferred_city = st.selectbox("意向城市", ["不限"] + city_options)
    with m3:
        user_edu = st.selectbox("当前学历", ["大专","本科","硕士","博士"], index=1)
    with m4:
        expected_salary = st.number_input("期望月薪", min_value=0, max_value=30000, value=5000, step=500)

    ranked = rank_jobs(filtered, user_skills, preferred_city, user_edu, expected_salary)
    top = ranked.head(10).copy()
    st.markdown("### Top 10 推荐岗位")
    show_cols = ["job_name","company_name","city","salary","education","match_score","matched_skills","missing_skills"]
    rename = {"job_name":"岗位","company_name":"公司","city":"城市","salary":"薪资","education":"学历要求","match_score":"匹配度","matched_skills":"已匹配技能","missing_skills":"建议补充技能"}
    top_show = top[show_cols].rename(columns=rename)
    top_show["匹配度"] = top_show["匹配度"].map(lambda x: f"{x:.1f}%")
    st.dataframe(top_show, width="stretch", hide_index=True)

    if user_skills:
        missing = top["missing_skills"].str.split("、").explode()
        missing = missing[(missing.notna()) & (missing != "暂无") & (~missing.isin(user_skills))]
        rec = "、".join(missing.value_counts().head(5).index.tolist()) or "暂无"
        st.success(f"根据前10个推荐岗位，你最值得优先补充的技能：**{rec}**")
    else:
        st.warning("请选择至少一项技能，匹配结果才更有参考价值。")

with dat:
    st.markdown("### 数据与方法说明")
    st.markdown("""
- 当前内置 **1200 条演示岗位数据**，用于展示完整分析流程；数据为模拟样例，不代表真实市场行情。
- 原始字段包括岗位、公司、城市、原始薪资、学历、经验、行业、技能和发布日期。
- 清洗过程包括：去重、缺失值填补、薪资单位统一、异常值过滤、技能拆分。
- 岗位匹配采用加权规则：技能 65%、城市 10%、学历 10%、经验 5%、薪资 10%。
- 替换 `data/raw/jobs_raw.csv` 后，运行 `python src/data_cleaning.py` 即可重新生成分析数据。
    """)
    st.download_button("下载当前筛选数据 CSV", filtered.to_csv(index=False).encode("utf-8-sig"), "filtered_jobs.csv", "text/csv")
    st.dataframe(filtered.head(100), width="stretch", hide_index=True)
