from __future__ import annotations

from pathlib import Path

import pandas as pd

TEAM_REQUIRED_COLUMNS = {
    "member_id",
    "member_name",
    "team",
    "role",
    "weekly_capacity_hours",
}

TASK_REQUIRED_COLUMNS = {
    "task_id",
    "task_name",
    "category",
    "team",
    "owner_id",
    "week_start",
    "estimated_hours",
    "priority",
    "status",
}


def _validate_columns(df: pd.DataFrame, required: set[str], label: str) -> None:
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"{label} is missing required columns: {sorted(missing)}")


def load_team_members(source: str | Path | bytes) -> pd.DataFrame:
    df = pd.read_csv(source)
    _validate_columns(df, TEAM_REQUIRED_COLUMNS, "team_members.csv")
    df["weekly_capacity_hours"] = pd.to_numeric(df["weekly_capacity_hours"], errors="coerce").fillna(0.0)
    return df


def load_tasks(source: str | Path | bytes) -> pd.DataFrame:
    df = pd.read_csv(source)
    _validate_columns(df, TASK_REQUIRED_COLUMNS, "tasks.csv")
    df["week_start"] = pd.to_datetime(df["week_start"], errors="coerce").dt.date
    df["estimated_hours"] = pd.to_numeric(df["estimated_hours"], errors="coerce").fillna(0.0)
    df["owner_id"] = df["owner_id"].fillna("").astype(str)
    return df
