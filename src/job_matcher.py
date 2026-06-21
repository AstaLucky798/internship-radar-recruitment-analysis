from __future__ import annotations

import pandas as pd

EDU_LEVEL = {"大专": 1, "本科": 2, "硕士": 3, "博士": 4}


def split_skills(value: str) -> set[str]:
    return {x.strip() for x in str(value).replace(",", "、").split("、") if x.strip()}


def calculate_match_score(
    row: pd.Series,
    user_skills: list[str],
    preferred_city: str = "不限",
    user_education: str = "本科",
    expected_salary: float = 0,
) -> tuple[float, list[str], list[str]]:
    job_skills = split_skills(row.get("skills", ""))
    selected = set(user_skills)
    matched = sorted(job_skills & selected)
    missing = sorted(job_skills - selected)

    # 技能匹配是核心，占65%。分母使用岗位技能数，表示“岗位要求被满足的比例”。
    skill_score = len(matched) / max(len(job_skills), 1)
    city_score = 1.0 if preferred_city in ("不限", row.get("city")) else 0.0
    edu_score = 1.0 if EDU_LEVEL.get(user_education, 0) >= EDU_LEVEL.get(row.get("education", "本科"), 2) else 0.0
    exp_score = 1.0 if row.get("experience") in ("不限", "在校/应届", "1年以内") else 0.4

    avg_salary = float(row.get("salary_avg", 0) or 0)
    salary_score = 1.0 if expected_salary <= 0 or avg_salary >= expected_salary else max(avg_salary / expected_salary, 0)

    final = 100 * (
        skill_score * 0.65
        + city_score * 0.10
        + edu_score * 0.10
        + exp_score * 0.05
        + salary_score * 0.10
    )
    return round(final, 1), matched, missing


def rank_jobs(df: pd.DataFrame, user_skills: list[str], preferred_city: str = "不限",
              user_education: str = "本科", expected_salary: float = 0) -> pd.DataFrame:
    result = df.copy()
    scores = result.apply(
        lambda row: calculate_match_score(row, user_skills, preferred_city, user_education, expected_salary),
        axis=1,
    )
    result["match_score"] = [x[0] for x in scores]
    result["matched_skills"] = ["、".join(x[1]) or "暂无" for x in scores]
    result["missing_skills"] = ["、".join(x[2][:5]) or "暂无" for x in scores]
    return result.sort_values(["match_score", "salary_avg"], ascending=[False, False])
