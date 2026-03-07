import pandas as pd

from capacity_cockpit.metrics import (
    build_exception_report,
    build_member_capacity_view,
    build_team_capacity_view,
    build_unassigned_view,
    summarize_kpis,
)


def _sample_team():
    return pd.DataFrame(
        [
            {
                "member_id": "A",
                "member_name": "Alice",
                "team": "Finance",
                "role": "Manager",
                "weekly_capacity_hours": 40,
            },
            {"member_id": "B", "member_name": "Bob", "team": "Finance", "role": "Analyst", "weekly_capacity_hours": 40},
        ]
    )


def _sample_tasks():
    return pd.DataFrame(
        [
            {
                "task_id": "1",
                "task_name": "Close",
                "category": "Month-End",
                "team": "Finance",
                "owner_id": "A",
                "week_start": pd.to_datetime("2026-03-02").date(),
                "estimated_hours": 45,
                "priority": "High",
                "status": "Open",
            },
            {
                "task_id": "2",
                "task_name": "Review",
                "category": "Reporting",
                "team": "Finance",
                "owner_id": "B",
                "week_start": pd.to_datetime("2026-03-02").date(),
                "estimated_hours": 20,
                "priority": "Medium",
                "status": "Open",
            },
            {
                "task_id": "3",
                "task_name": "Unassigned",
                "category": "Controls",
                "team": "Finance",
                "owner_id": "",
                "week_start": pd.to_datetime("2026-03-02").date(),
                "estimated_hours": 10,
                "priority": "Low",
                "status": "Open",
            },
        ]
    )


def test_member_capacity_flags_overload():
    member_capacity = build_member_capacity_view(_sample_team(), _sample_tasks())
    alice = member_capacity.loc[member_capacity["member_id"] == "A"].iloc[0]
    assert alice["capacity_flag"] == "Overloaded"
    assert round(alice["utilization_pct"], 2) == 112.5


def test_team_capacity_rolls_up():
    member_capacity = build_member_capacity_view(_sample_team(), _sample_tasks())
    team_capacity = build_team_capacity_view(member_capacity)
    row = team_capacity.iloc[0]
    assert row["weekly_capacity_hours"] == 80
    assert row["assigned_hours"] == 65
    assert round(row["utilization_pct"], 2) == 81.25


def test_unassigned_work_detected():
    unassigned = build_unassigned_view(_sample_tasks())
    row = unassigned.iloc[0]
    assert row["task_count"] == 1
    assert row["unassigned_hours"] == 10


def test_exception_report_includes_unassigned_and_overload():
    member_capacity = build_member_capacity_view(_sample_team(), _sample_tasks())
    exceptions = build_exception_report(member_capacity, _sample_tasks())
    assert "Overloaded" in set(exceptions["exception_type"])
    assert "Unassigned Work" in set(exceptions["exception_type"])


def test_kpi_summary():
    member_capacity = build_member_capacity_view(_sample_team(), _sample_tasks())
    summary = summarize_kpis(member_capacity)
    assert summary["total_capacity_hours"] == 80.0
    assert summary["total_assigned_hours"] == 65.0
