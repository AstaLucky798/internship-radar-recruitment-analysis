from __future__ import annotations

import re
from pathlib import Path
import numpy as np
import pandas as pd


def parse_salary(value: str) -> tuple[float, float, float]:
    """把常见招聘薪资统一为月薪（按22个工作日；13/14薪折算为月均）。"""
    text = str(value).strip().upper().replace(" ", "")
    numbers = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", text)]
    if len(numbers) < 2:
        return np.nan, np.nan, np.nan

    low, high = numbers[0], numbers[1]
    if "元/天" in text or "/天" in text:
        low, high = low * 22, high * 22
    elif "K" in text:
        low, high = low * 1000, high * 1000
        if "13薪" in text:
            low, high = low * 13 / 12, high * 13 / 12
        elif "14薪" in text:
            low, high = low * 14 / 12, high * 14 / 12

    return round(low, 2), round(high, 2), round((low + high) / 2, 2)


def clean_jobs(raw_path: str | Path, output_path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(raw_path)
    df = df.drop_duplicates(subset=["job_name", "company_name", "city", "salary", "skills"]).copy()
    df["company_size"] = df["company_size"].fillna("未知")
    df["education"] = df["education"].fillna("本科")

    salary_df = pd.DataFrame(df["salary"].apply(parse_salary).tolist(),
                             columns=["salary_min", "salary_max", "salary_avg"],
                             index=df.index)
    df = pd.concat([df, salary_df], axis=1)
    df = df[df["salary_avg"].between(2500, 30000)].copy()
    df["skill_count"] = df["skills"].fillna("").str.split("、").str.len()
    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce").dt.strftime("%Y-%m-%d")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    return df


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    result = clean_jobs(root / "data/raw/jobs_raw.csv", root / "data/processed/jobs_clean.csv")
    print(f"清洗完成：{len(result)} 条")
