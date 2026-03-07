# Capacity Cockpit

Finance teams running month-end close on spreadsheets and inbox follow-ups have no easy way to answer: *who is overloaded this week, do we have enough capacity to close on time, and where is work sitting unassigned?* Capacity Cockpit is a lightweight Streamlit dashboard that answers those questions from two CSVs — a team list and a task list.

---

## What it does

Upload your team members and tasks, then get:

- **Weekly utilization by person and by team** — capacity hours vs assigned hours, flagged as OK / Near Capacity / Overloaded
- **Unassigned work visibility** — tasks with no owner, grouped by team and week
- **Exception report** — overloaded and near-capacity rows + unassigned tasks, exportable as CSV
- **KPI summary bar** — total capacity, assigned, available, utilization %, overloaded count, near-capacity count
- **Filters** — by team and by week, applied across all views simultaneously
- **Sample finance dataset** included — covers month-end close, bank recon, VAT, payroll, AP/AR, treasury, audit support

---

## Project structure

```
capacity-cockpit/
├── data/
│   ├── team_members.csv       # Sample: 7-person finance team
│   └── tasks.csv              # Sample: 18 tasks across 2 weeks
├── src/capacity_cockpit/
│   ├── data.py                # CSV loaders with column validation
│   └── metrics.py             # Capacity, utilization, exception, KPI logic
├── tests/
│   └── test_metrics.py        # 5 unit tests
├── streamlit_app.py           # Dashboard entrypoint
└── pyproject.toml
```

---

## Quickstart

```bash
git clone https://github.com/Chezhira/capacity-cockpit.git
cd capacity-cockpit
pip install -e .
streamlit run streamlit_app.py
```

The app opens on the bundled sample dataset. Upload your own CSVs from the sidebar to replace it.

---

## Data format

### `team_members.csv`

| Column | Description |
|---|---|
| `member_id` | Unique identifier (e.g. FIN001) |
| `member_name` | Display name |
| `team` | Team name |
| `role` | Job title |
| `weekly_capacity_hours` | Available hours per week |

### `tasks.csv`

| Column | Description |
|---|---|
| `task_id` | Unique identifier |
| `task_name` | Task description |
| `category` | e.g. Month-End, Reconciliation, Tax |
| `team` | Owning team |
| `owner_id` | `member_id` of assignee — leave blank for unassigned |
| `week_start` | ISO date e.g. `2026-03-02` |
| `estimated_hours` | Effort estimate |
| `priority` | High / Medium / Low |
| `status` | Open / In Progress / Done |

---

## Capacity flags

| Flag | Threshold |
|---|---|
| OK | Utilization < 85% |
| Near Capacity | Utilization ≥ 85% |
| Overloaded | Utilization > 100% |

---

## Finance use cases in the sample data

Month-end close · Bank reconciliation · Intercompany recon · VAT return · AP payment runs · AR collections · Payroll review · Cash forecasting · Board pack · Audit support · Inventory controls · Odoo master data

---

## Running tests

```bash
pip install pytest
pytest -v
```

---

## Next sensible upgrades

- Role-based capacity assumptions
- Recurring task templates
- Scenario planning for new hires / resignations / leave
- Entity-level views for multi-company teams
- SLA / due-date breach forecasting
- Authentication and database persistence
- PDF / board pack export

---

## Author

**Zahidah Murira** · Finance Lead · CMA · CGBA · CFA Level I  
[github.com/Chezhira](https://github.com/Chezhira)
