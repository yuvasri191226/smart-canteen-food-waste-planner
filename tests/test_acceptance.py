import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
import joblib
from src import decide
from src.config import PROCESSED, MODELS, ROOT, load_costs
from src.features import add_demand_estimate
from src.validate import clean

@pytest.fixture(scope="module")
def data():
    return pd.read_csv(PROCESSED, parse_dates=["service_date"]), joblib.load(MODELS / "latest.joblib")

def test_at01_sellout_is_not_full_demand(data):
    est = add_demand_estimate(data[0])
    out = est[est.stockout_flag == 1]
    assert (out.demand_est >= out.units_sold).all()
    assert (out.demand_est > out.units_sold).any()

def test_at02_cancelled_event_changes_advice(data):
    df, b = data
    date = decide.next_service_date(df)
    with_event = decide.recommend(decide.forecast(df, b, date, event=1)).prepare
    cancelled = decide.recommend(decide.forecast(df, b, date, event=0)).prepare
    print(pd.DataFrame({"event": with_event, "cancelled": cancelled}))
    assert cancelled.sum() < with_event.sum()

def test_at03_higher_penalty_prepares_more(data):
    df, b = data
    fc = decide.forecast(df, b, decide.next_service_date(df))
    low, high = decide.recommend(fc, penalty=0.5), decide.recommend(fc, penalty=3.0)
    print(pd.DataFrame({"qty_low": low.prepare, "qty_high": high.prepare,
                        "waste_low": low.waste_cost, "waste_high": high.waste_cost}))
    assert (high.prepare >= low.prepare).all() and high.prepare.sum() > low.prepare.sum()
    assert high.waste_cost.sum() > low.waste_cost.sum()

def test_reconciliation(data):
    df = data[0]
    assert (df.units_prepared == df.units_sold + df.leftover_units).all()

def test_bad_file_is_rejected():
    with pytest.raises(ValueError, match="Missing columns"):
        clean(pd.DataFrame({"a": [1]}))

def test_closed_day_prepares_nothing(data):
    df, b = data
    assert decide.recommend(decide.forecast(df, b, decide.next_service_date(df), closed=True)).prepare.sum() == 0

def _login(at: AppTest, username: str = "manager", password: str = "prepwise123") -> AppTest:
    at.text_input(key="login_username").set_value(username)
    at.text_input(key="login_password").set_value(password)
    at.button[0].click().run()
    return at

def test_login_flow():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception
    assert len(at.sidebar.radio) == 0
    _login(at, "manager", "wrong")
    assert len(at.error) == 1
    assert len(at.sidebar.radio) == 0
    _login(at, "manager", "prepwise123")
    assert not at.exception
    assert len(at.sidebar.radio) == 1
    at.sidebar.button(key="logout_btn").click().run()
    assert not at.exception
    assert len(at.sidebar.radio) == 0

@pytest.mark.parametrize("page", ["Overview", "Prep Sheet", "Analytics", "What-if", "Data Check", "Settings"])
def test_every_page_loads(page):
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    _login(at)
    at.sidebar.radio[0].set_value(page).run()
    assert not at.exception
