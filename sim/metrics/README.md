# metrics/ (whole database, not the thesis cohort)

These five files are the original metric exports of the `nuuops_thesis` database after SIM-20261201-A. They count every row in the database, pilot rows included. They are not the 90 case plans of the campaign.

| File | Content | Database totals |
|---|---|---|
| success-rate.csv | Plans by end state | 100 plans: 99 completed, 1 failed |
| invalid-outputs.csv | PROPOSED rows and CHECK_REJECTED catches | 110 proposals, 0 caught |
| approval-overhead.csv | Time from card to decision, per plan and revision | 75 decisions |
| audit-consistency.csv | Audit order checks | 0 problems in each check |
| proposals-without-commit.csv | PROPOSED rows with no build commit | 0 |

Thesis counts come from `case-analysis.csv` (one row per case run, labels by the student) and `pivot_counts.py`. Plan ids of the campaign are in `case-plan-ids.txt`. Do not cite the totals above as campaign results.

Decision of the student, 3 Dec 2026: keep these files unchanged and use them only as whole database checks.
