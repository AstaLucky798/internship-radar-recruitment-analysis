# 实习雷达：招聘数据分析与岗位匹配平台

一个面向数据分析、Python开发和大数据方向实习岗位的可视化分析项目。

## 核心功能

- 城市、岗位、学历和薪资的多条件筛选
- 岗位数量、行业分布、学历要求和薪资差异分析
- 高频技能、技能需求量与薪资关系分析
- 基于技能重合度、城市、学历、经验和薪资的岗位匹配
- 筛选结果 CSV 下载

## 技术栈

Python、pandas、Plotly、Streamlit

## 快速启动

### Windows

双击 `启动项目.bat`。

### 命令行

```bash
pip install -r requirements.txt
streamlit run app.py
```

浏览器通常会自动打开：`http://localhost:8501`

## 项目结构

```text
实习雷达_招聘数据分析项目/
├── app.py
├── requirements.txt
├── 启动项目.bat
├── data/
│   ├── raw/jobs_raw.csv
│   └── processed/jobs_clean.csv
├── src/
│   ├── data_cleaning.py
│   └── job_matcher.py
├── assets/
│   └── 项目预览.png
└── report/
    └── 项目说明.md
```

## 数据说明

当前附带 1200 条模拟招聘数据，只用于演示分析和匹配流程，不代表真实招聘市场。
把真实公开数据替换到 `data/raw/jobs_raw.csv` 后，执行：

```bash
python src/data_cleaning.py
```

即可生成新的 `jobs_clean.csv`。

## 面试可讲的技术点

1. 为什么要统一日薪、K/月、13薪等不同薪资格式。
2. 如何处理重复值、缺失值和异常值。
3. 技能字段如何拆分并完成频次统计。
4. 为什么岗位匹配中技能权重最高。
5. 规则评分的局限，以及如何升级为 TF-IDF 或学习排序模型。
