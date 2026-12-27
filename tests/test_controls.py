import pandas as pd

from capacity_cockpit.metrics import (
    build_member_capacity_view,
    build_team_capacity_view,
)


def test_zero_capacity():
    team = pd.DataFrame([dict(member_id="A", weekly_capacity_hours=0, team="T", member_name="A")])
    for hours, expected in [(8, "Overloaded"), (0, "Unavailable")]:
        tasks = pd.DataFrame([dict(owner_id="A", week_start="2026-11-02", estimated_hours=hours)])
        view = build_member_capacity_view(team, tasks)
        for frame in [view, build_team_capacity_view(view)]:
            assert frame.capacity_flag.iloc[0] == expected
            assert pd.isna(frame.utilization_pct.iloc[0])
