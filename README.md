# Smart Canteen Food Waste Planner (ML-05)
Demo project. **All data is synthetic.**

## Setup
    python -m venv .venv
    .venv\Scripts\activate        # Windows   (Mac/Linux: source .venv/bin/activate)
    pip install -r requirements.txt

## Run
    python run_all.py             # data, checks, training, figures
    streamlit run app.py          # dashboard at http://localhost:8501
    python -m pytest -q           # tests
    python -m src.make_report     # rebuild the report PDF

## Folders
- src/generate.py (data), validate.py (checks), features.py, train.py, decide.py (quantity rule), report.py
- app.py (dashboard), tests/, data/, models/, reports/, docs/

## Mentor holdout / variation
Replace data/raw/canteen_synthetic.csv with a file in the same format, then run:
`python -c "from src import validate,train; train.train(validate.run()[0])"`
(`run_all.py` would overwrite the raw file with synthetic data.)
Change costs in the app under Settings. New items must also be added in src/config.py.

## Not included
Tamil toggle, weather input, your SRS.pdf, the demo video and real spot counts.
