from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from capacity_cockpit.data import load_tasks, load_team_members
from capacity_cockpit.metrics import (
    build_exception_report,
    build_member_capacity_view,
    build_team_capacity_view,
    build_unassigned_view,
    summarize_kpis,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

st.set_page_config(page_title="Capacity Cockpit", layout="wide")
st.title("Capacity Cockpit")
st.caption("A lightweight capacity planning dashboard for finance teams and accounting firms.")

st.sidebar.header("Data")
team_file = st.sidebar.file_uploader("Upload team_members.csv", type=["csv"])
task_file = st.sidebar.file_uploader("Upload tasks.csv", type=["csv"])

with st.sidebar.expander("Use the bundled sample data"):
    st.write("If you do not upload files, the app will use the included finance sample dataset.")

try:
    team_df = load_team_members(team_file or (DATA_DIR / "team_members.csv"))
    task_df = load_tasks(task_file or (DATA_DIR / "tasks.csv"))
except Exception as exc:
    st.error(f"Could not load data: {exc}")
    st.stop()

member_capacity = build_member_capacity_view(team_df, task_df)
team_capacity = build_team_capacity_view(member_capacity)
unassigned = build_unassigned_view(task_df)
exceptions = build_exception_report(member_capacity, task_df)
kpis = summarize_kpis(member_capacity)

available_teams = sorted(team_capacity["team"].dropna().unique().tolist())
selected_teams = st.sidebar.multiselect("Filter by team", available_teams, default=available_teams)

available_weeks = sorted(pd.to_datetime(member_capacity["week_start"]).dt.date.unique().tolist())
selected_weeks = st.sidebar.multiselect("Filter by week", available_weeks, default=available_weeks)

member_capacity = member_capacity[
    member_capacity["team"].isin(selected_teams) & member_capacity["week_start"].isin(selected_weeks)
]
team_capacity = team_capacity[
    team_capacity["team"].isin(selected_teams) & team_capacity["week_start"].isin(selected_weeks)
]
unassigned = unassigned[unassigned["team"].isin(selected_teams) & unassigned["week_start"].isin(selected_weeks)]
exceptions = exceptions[exceptions["team"].isin(selected_teams) & exceptions["week_start"].isin(selected_weeks)]

col1, col2, col3, col4, col5, col6 = st.columns(6)
col1.metric("Capacity Hours", f"{kpis['total_capacity_hours']:.0f}")
col2.metric("Assigned Hours", f"{kpis['total_assigned_hours']:.0f}")
col3.metric("Available Hours", f"{kpis['total_available_hours']:.0f}")
col4.metric("Utilization", f"{kpis['utilization_pct']:.1f}%")
col5.metric("Overloaded", f"{kpis['overloaded_person_weeks']}")
col6.metric("Near Capacity", f"{kpis['near_capacity_person_weeks']}")

st.subheader("Team capacity by week")
if not team_capacity.empty:
    team_capacity_chart = px.bar(
        team_capacity,
        x="week_start",
        y="utilization_pct",
        color="team",
        barmode="group",
        hover_data=["weekly_capacity_hours", "assigned_hours", "available_hours", "capacity_flag"],
    )
    st.plotly_chart(team_capacity_chart, use_container_width=True)
    st.dataframe(team_capacity, use_container_width=True)
else:
    st.info("No team capacity rows match the selected filters.")

left, right = st.columns(2)

with left:
    st.subheader("Individual utilization")
    if not member_capacity.empty:
        member_chart = px.bar(
            member_capacity,
            x="member_name",
            y="utilization_pct",
            color="team",
            hover_data=["week_start", "assigned_hours", "weekly_capacity_hours", "available_hours", "capacity_flag"],
        )
        st.plotly_chart(member_chart, use_container_width=True)
        st.dataframe(member_capacity, use_container_width=True)
    else:
        st.info("No member capacity rows match the selected filters.")

with right:
    st.subheader("Unassigned work")
    if not unassigned.empty:
        unassigned_chart = px.bar(
            unassigned,
            x="week_start",
            y="unassigned_hours",
            color="team",
            hover_data=["task_count"],
            barmode="group",
        )
        st.plotly_chart(unassigned_chart, use_container_width=True)
        st.dataframe(unassigned, use_container_width=True)
    else:
        st.success("No unassigned work in the current view.")

st.subheader("Exception report")
if not exceptions.empty:
    st.dataframe(exceptions, use_container_width=True)
    csv_bytes = exceptions.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download exception report",
        data=csv_bytes,
        file_name="capacity_cockpit_exceptions.csv",
        mime="text/csv",
    )
else:
    st.success("No near-capacity, overloaded, or unassigned exceptions in the current view.")

st.subheader("Task detail")
st.dataframe(
    task_df[task_df["team"].isin(selected_teams) & task_df["week_start"].isin(selected_weeks)], use_container_width=True
)
