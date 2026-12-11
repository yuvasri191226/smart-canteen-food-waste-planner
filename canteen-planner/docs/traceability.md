| Requirement | Where | Test / evidence |
|---|---|---|
| FR-01 reconciliation | src/validate.py | test_reconciliation, reports/cleaning_log.csv |
| FR-02 baseline and model | src/train.py | reports/results_table.csv |
| FR-03 safe quantity, censoring | src/features.py, src/decide.py | test_at01 |
| FR-04 three policies | src/decide.py, src/report.py | reports/policy_simulation.csv |
| FR-05 uncertainty, override | app.py Prep Sheet | app screenshot, data/override_log.csv |
| NFR-01 food safety and shelf life | app.py, no carry-over | What-if warning |
| NFR-02 declared costs and horizon | app.py captions, data/cost_sheet.csv | screenshot |
| NFR-03 closure correction | sidebar "Canteen closed" | test_closed_day_prepares_nothing |
| AT-01, AT-02, AT-03 | tests/test_acceptance.py | reports/test_log.txt |
