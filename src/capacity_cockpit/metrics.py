from __future__ import annotations

import pandas as pd


def build_member_capacity_view(team_df: pd.DataFrame, task_df: pd.DataFrame) -> pd.DataFrame:
    tasks = task_df.copy()
    assigned = tasks[tasks["owner_id"].astype(str).str.strip() != ""].copy()

    demand = (
        assigned.groupby(["owner_id", "week_start"], dropna=False)["estimated_hours"]
        .sum()
        .rename("assigned_hours")
        .reset_index()
    )

    members = team_df.copy()
    members["key"] = 1
    weeks = pd.DataFrame({"week_start": sorted(task_df["week_start"].dropna().unique())})
    if weeks.empty:
        weeks = pd.DataFrame({"week_start": [pd.Timestamp.today().date()]})
    weeks["key"] = 1

    member_weeks = members.merge(weeks, on="key").drop(columns=["key"])

    result = member_weeks.merge(
        demand,
        how="left",
        left_on=["member_id", "week_start"],
        right_on=["owner_id", "week_start"],
    ).drop(columns=["owner_id"], errors="ignore")

    result["assigned_hours"] = result["assigned_hours"].fillna(0.0)
    result["available_hours"] = result["weekly_capacity_hours"] - result["assigned_hours"]
    result["utilization_pct"] = (result["assigned_hours"] / result["weekly_capacity_hours"]).replace(
        [float("inf")], 0.0
    ).fillna(0.0) * 100

    result["capacity_flag"] = "OK"
    result.loc[result["utilization_pct"] >= 85, "capacity_flag"] = "Near Capacity"
    result.loc[result["utilization_pct"] > 100, "capacity_flag"] = "Overloaded"

    unavailable = result["weekly_capacity_hours"] <= 0
    result.loc[unavailable, "utilization_pct"] = float("nan")
    result.loc[unavailable, "capacity_flag"] = "Unavailable"
    result.loc[unavailable & (result["assigned_hours"] > 0), "capacity_flag"] = "Overloaded"
    return result.sort_values(["week_start", "team", "member_name"]).reset_index(drop=True)


def build_team_capacity_view(member_capacity_df: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        member_capacity_df.groupby(["team", "week_start"], dropna=False)[
            ["weekly_capacity_hours", "assigned_hours", "available_hours"]
        ]
        .sum()
        .reset_index()
    )
    grouped["utilization_pct"] = (grouped["assigned_hours"] / grouped["weekly_capacity_hours"]).replace(
        [float("inf")], 0.0
    ).fillna(0.0) * 100
    grouped["capacity_flag"] = "OK"
    grouped.loc[grouped["utilization_pct"] >= 85, "capacity_flag"] = "Near Capacity"
    grouped.loc[grouped["utilization_pct"] > 100, "capacity_flag"] = "Overloaded"
    unavailable = grouped["weekly_capacity_hours"] <= 0
    grouped.loc[unavailable, "utilization_pct"] = float("nan")
    grouped.loc[unavailable, "capacity_flag"] = "Unavailable"
    grouped.loc[unavailable & (grouped["assigned_hours"] > 0), "capacity_flag"] = "Overloaded"
    return grouped.sort_values(["week_start", "team"]).reset_index(drop=True)


def build_unassigned_view(task_df: pd.DataFrame) -> pd.DataFrame:
    unassigned = task_df[task_df["owner_id"].astype(str).str.strip() == ""].copy()
    if unassigned.empty:
        return pd.DataFrame(
            columns=[
                "week_start",
                "team",
                "task_count",
                "unassigned_hours",
            ]
        )

    grouped = (
        unassigned.groupby(["week_start", "team"], dropna=False)
        .agg(task_count=("task_id", "count"), unassigned_hours=("estimated_hours", "sum"))
        .reset_index()
    )
    return grouped.sort_values(["week_start", "team"]).reset_index(drop=True)


def build_exception_report(member_capacity_df: pd.DataFrame, task_df: pd.DataFrame) -> pd.DataFrame:
    overloaded = member_capacity_df[member_capacity_df["capacity_flag"].isin(["Near Capacity", "Overloaded"])].copy()
    overloaded["exception_type"] = overloaded["capacity_flag"]

    overloaded = overloaded[
        [
            "exception_type",
            "week_start",
            "team",
            "member_name",
            "assigned_hours",
            "weekly_capacity_hours",
            "available_hours",
            "utilization_pct",
        ]
    ]

    unassigned = task_df[task_df["owner_id"].astype(str).str.strip() == ""].copy()
    if not unassigned.empty:
        unassigned = (
            unassigned.groupby(["week_start", "team"], dropna=False)
            .agg(assigned_hours=("estimated_hours", "sum"))
            .reset_index()
        )
        unassigned["exception_type"] = "Unassigned Work"
        unassigned["member_name"] = "Unassigned"
        unassigned["weekly_capacity_hours"] = 0.0
        unassigned["available_hours"] = 0.0
        unassigned["utilization_pct"] = 0.0
        unassigned = unassigned[
            [
                "exception_type",
                "week_start",
                "team",
                "member_name",
                "assigned_hours",
                "weekly_capacity_hours",
                "available_hours",
                "utilization_pct",
            ]
        ]
    else:
        unassigned = pd.DataFrame(columns=overloaded.columns)

    combined = pd.concat([overloaded, unassigned], ignore_index=True)
    if combined.empty:
        return pd.DataFrame(columns=overloaded.columns)
    return combined.sort_values(["week_start", "team", "exception_type", "member_name"]).reset_index(drop=True)


def summarize_kpis(member_capacity_df: pd.DataFrame) -> dict[str, float]:
    total_capacity = float(member_capacity_df["weekly_capacity_hours"].sum())
    total_assigned = float(member_capacity_df["assigned_hours"].sum())
    total_available = float(member_capacity_df["available_hours"].sum())
    utilization_pct = (total_assigned / total_capacity * 100) if total_capacity > 0 else float("nan")

    overloaded_people = int((member_capacity_df["capacity_flag"] == "Overloaded").sum())
    near_capacity_people = int((member_capacity_df["capacity_flag"] == "Near Capacity").sum())

    return {
        "total_capacity_hours": round(total_capacity, 2),
        "total_assigned_hours": round(total_assigned, 2),
        "total_available_hours": round(total_available, 2),
        "utilization_pct": round(utilization_pct, 2),
        "overloaded_person_weeks": overloaded_people,
        "near_capacity_person_weeks": near_capacity_people,
    }
