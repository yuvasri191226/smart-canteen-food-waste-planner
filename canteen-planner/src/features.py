"""Past-only features. Nothing from the predicted day's sales is used as input."""
import numpy as np
import pandas as pd
from .config import ITEMS

DAY_TYPES = ["working", "exam", "holiday"]
FEATURES = (["event_flag", "day_of_week", "lag_1", "lag_week", "rolling_mean_5", "was_stockout"]
            + [f"day_{d}" for d in DAY_TYPES] + [f"item_{i}" for i in ITEMS])

def add_demand_estimate(df, impute=True):
    """Stock-out sales are a LOWER BOUND. Estimate = max(sold, mean of past uncensored same-weekday sales)."""
    df = df.sort_values(["item_id", "service_date"]).copy()
    df["day_of_week"] = df.service_date.dt.dayofweek
    est = df.units_sold.astype(float)
    if impute:
        history = {}
        for i, r in df.iterrows():
            key = (r.item_id, r.day_of_week)
            past = history.setdefault(key, [])
            if r.stockout_flag and past:
                est[i] = max(r.units_sold, np.mean(past[-4:]))
            elif not r.stockout_flag and r.closure_flag == 0 and r.day_type == "working" and not r.event_flag:
                past.append(r.units_sold)
    df["demand_est"] = est
    return df

def build(df, impute=True):
    df = add_demand_estimate(df, impute)
    open_days = df[df.closure_flag == 0].copy()  # closures would distort lags
    g = open_days.groupby("item_id")
    open_days["lag_1"] = g.demand_est.shift(1)
    open_days["lag_week"] = open_days.groupby(["item_id", "day_of_week"]).demand_est.shift(1)
    open_days["rolling_mean_5"] = g.demand_est.transform(lambda s: s.shift(1).rolling(5).mean())
    open_days["was_stockout"] = g.stockout_flag.shift(1)
    for d in DAY_TYPES: open_days[f"day_{d}"] = (open_days.day_type == d).astype(int)
    for i in ITEMS: open_days[f"item_{i}"] = (open_days.item_id == i).astype(int)
    return open_days.dropna(subset=["lag_1", "lag_week", "rolling_mean_5", "was_stockout"])
