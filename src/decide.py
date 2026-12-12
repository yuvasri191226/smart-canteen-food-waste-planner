"""Forecast -> recommended quantity -> expected cost. No leftover is carried to another day."""
from statistics import NormalDist
import numpy as np
import pandas as pd
from .config import ITEMS, load_costs
from .features import FEATURES, build

N = NormalDist()

def next_service_date(df):
    d = df.service_date.max() + pd.Timedelta(days=1)
    return d + pd.Timedelta(days=1) if d.dayofweek == 6 else d

def forecast(df, bundle, date, day_type="working", event=0, closed=False):
    """Per-item mean demand for `date`."""
    hist = df[df.service_date < pd.Timestamp(date)]
    future = pd.DataFrame([{"service_date": pd.Timestamp(date), "item_id": i, "meal_slot": v[1], "units_sold": 0,
                            "units_prepared": 0, "stockout_flag": 0, "closure_flag": 0,
                            "event_flag": int(event), "day_type": day_type} for i, v in ITEMS.items()])
    rows = build(pd.concat([hist, future], ignore_index=True))
    rows = rows[rows.service_date == pd.Timestamp(date)].set_index("item_id").loc[list(ITEMS)]
    mean = np.clip(bundle["model"].predict(rows[FEATURES]), 0, None)
    out = pd.DataFrame({"item_id": list(ITEMS), "mean": 0 if closed else mean,
                        "sigma": [bundle["sigma"].get(i, 5) for i in ITEMS],
                        "last_week": 0 if closed else rows.lag_week.to_numpy()})
    return out.set_index("item_id")

def expected_cost(q, mean, sigma, waste_cost, short_cost):
    """Normal-demand expected waste and lost-sales cost for preparing q units."""
    if mean <= 0: return waste_cost * q, 0.0
    z = (q - mean) / sigma
    short = sigma * (N.pdf(z) - z * (1 - N.cdf(z)))
    return waste_cost * max(q - mean + short, 0), short_cost * short

def recommend(fc, costs=None, penalty=None):
    costs = load_costs() if costs is None else costs
    rows = []
    for item, f in fc.iterrows():
        c = costs.loc[item]
        mult = c.penalty_multiplier if penalty is None else penalty
        waste, short = float(c.unit_cost), max(float(c.price - c.unit_cost), 0) * mult
        ratio = float(np.clip(short / (short + waste) if short + waste else 0.5, 0.02, 0.98))
        mean, sd = float(f["mean"]), float(f.sigma)
        qty = 0 if mean <= 0 else int(round(mean + N.inv_cdf(ratio) * sd))
        qty = max(qty, 0)
        w, l = expected_cost(qty, mean, sd, waste, short)
        rows.append({"item_id": item, "item": ITEMS[item][0], "forecast": round(mean),
                     "low": max(round(mean - 1.28 * sd), 0), "high": round(mean + 1.28 * sd) if mean else 0,
                     "prepare": qty, "service_level": round(ratio, 2), "hold_hours": int(c.shelf_life_hours),
                     "waste_cost": round(w), "lost_sales_cost": round(l)})
    return pd.DataFrame(rows).set_index("item_id")

def risk(q, mean, sigma):
    if mean <= 0: return "Closed" if q == 0 else "Waste risk"
    return "Waste risk" if q > mean + 0.6 * sigma else "Stock-out risk" if q < mean - 0.3 * sigma else "Balanced"

def policies(fc, rec, costs=None, penalty=None):
    costs = load_costs() if costs is None else costs
    totals = {}
    for name, qty in [("Same as last week", fc.last_week.round()), ("Forecast only", fc["mean"].round()),
                      ("Forecast + safety rule", rec.prepare)]:
        w = l = 0.0
        for item, f in fc.iterrows():
            c = costs.loc[item]
            mult = c.penalty_multiplier if penalty is None else penalty
            a, b = expected_cost(float(qty[item]), f["mean"], f.sigma, c.unit_cost,
                                 max(c.price - c.unit_cost, 0) * mult)
            w += a; l += b
        totals[name] = {"waste_cost": round(w), "lost_sales_cost": round(l), "total": round(w + l)}
    return pd.DataFrame(totals).T
