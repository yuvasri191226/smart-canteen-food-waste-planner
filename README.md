# PrepWise: Smart Canteen Food Waste Planner

How much of each menu item should a campus canteen prepare to reduce waste without running out too often? PrepWise forecasts demand for the next service and recommends a preparation quantity for six items.

> **Demo project (ML-05). All data is synthetic and all costs are assumed.** The results do not show real savings.

![Overview dashboard](reports/figures/app_overview.png)

## Features
- Item-wise demand forecast with a likely range
- Cost-based preparation quantity (waste cost vs shortage cost)
- Stock-out days treated as censored demand
- Manager override with reason, and closed-day handling
- What-if analysis for events and shortage penalty
- Comparison of three preparation policies
- Data validation (prepared = sold + leftover) with a cleaning log
- Prep sheet download (CSV and PDF) and ingredient shopping list
- Editable costs and model retraining

## Results (synthetic test days)

| Model | MAE (plates per item) |
|---|---|
| Same weekday last week (baseline) | 10.82 |
| Rolling average of 5 (baseline) | 7.66 |
| Linear Regression | 6.86 |
| Random Forest | 6.04 |
| **Gradient Boosting (chosen on validation days)** | **5.92** |

Errors are measured only on days without a stock-out, when true demand is visible. Filling in stock-out demand did not clearly improve accuracy on this data.

| Policy | Waste + lost sales cost |
|---|---|
| Same as last week | ₹15,214 |
| Forecast only | ₹8,957 |
| Forecast + safety rule | ₹8,422 |

## Tech stack
Python, pandas, NumPy, scikit-learn, Streamlit, Plotly, Matplotlib, ReportLab, pytest

## Getting started
```bash
git clone <your-repository-url>
cd <repository-folder>

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
python run_all.py               # generate data, validate, train
streamlit run app.py            # open http://localhost:8501
```

## Tests
Run `python run_all.py` once first, then:
```bash
python -m pytest -q
```
The tests cover:
- **AT-01:** sales on a sold-out day are not treated as full demand
- **AT-02:** cancelling an event changes the recommendation
- **AT-03:** a higher shortage penalty changes quantity and expected cost

## Project structure
```
app.py              Streamlit dashboard
run_all.py          Full data and training pipeline
src/                Data, validation, features, training, decision rule, UI
tests/              Acceptance tests
data/               Raw and processed data, cost sheet
reports/            Results, figures, test log, report
docs/               Use case, traceability, data manifest, journal
```

## Using other data
Replace `data/raw/canteen_synthetic.csv` with a file in the same format, then run:
```bash
python -c "from src import validate,train; train.train(validate.run()[0])"
```
Do not use `run_all.py` for this, because it overwrites the raw file with synthetic data.

## Limitations
- Synthetic data is simpler than real canteen demand
- Unplanned rushes cannot be predicted from the current features
- No weather input or real observed counts yet
- The app does not make food-safety judgements

## AI usage
An AI assistant (Claude) generated the code and documentation. See [docs/ai_usage.md](docs/ai_usage.md).
