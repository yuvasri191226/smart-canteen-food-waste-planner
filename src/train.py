"""Time-ordered training. Model is chosen on validation days; holdout is only reported."""
import json
from datetime import datetime
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from .config import MODELS, REPORTS, SEED
from .features import FEATURES, build

HOLDOUT_DAYS = VALID_DAYS = 18  # about three weeks each

def candidates():
    return {"linear_regression": LinearRegression(),
            "random_forest": RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=SEED),
            "gradient_boosting": GradientBoostingRegressor(n_estimators=200, max_depth=2,
                                                           learning_rate=0.05, random_state=SEED)}

def split(data):
    days = np.sort(data.service_date.unique())
    hold, valid = days[-HOLDOUT_DAYS], days[-HOLDOUT_DAYS - VALID_DAYS]
    return (data[data.service_date < valid],
            data[(data.service_date >= valid) & (data.service_date < hold)],
            data[data.service_date >= hold])

def metrics(actual, pred):
    e = np.asarray(pred) - np.asarray(actual)
    return {"mae": float(np.abs(e).mean()), "rmse": float(np.sqrt((e ** 2).mean())), "bias": float(e.mean())}

def predict(name, model, frame):
    if name == "baseline_last_week": return frame.lag_week.to_numpy()
    if name == "baseline_rolling_5": return frame.rolling_mean_5.to_numpy()
    return np.clip(model.predict(frame[FEATURES]), 0, None)

def train(df):
    results, experiments = [], {}
    for impute in (True, False):
        data = build(df, impute)
        tr, va, te = split(data)
        models = {"baseline_last_week": None, "baseline_rolling_5": None, **candidates()}
        for name, m in models.items():
            if m is not None: m.fit(tr[FEATURES], tr.demand_est)
            # score only on days where true demand was observable (no stock-out)
            v, t = va[va.stockout_flag == 0], te[te.stockout_flag == 0]
            row = {"model": name, "stockout_handling": "imputed" if impute else "raw_sales"}
            row.update({f"valid_{k}": x for k, x in metrics(v.units_sold, predict(name, m, v)).items()})
            row.update({f"holdout_{k}": x for k, x in metrics(t.units_sold, predict(name, m, t)).items()})
            results.append(row)
        experiments[impute] = (data, tr, va, te)
    results = pd.DataFrame(results).round(2)
    data, tr, va, te = experiments[True]
    ml = results[(results.stockout_handling == "imputed") & ~results.model.str.startswith("baseline")]
    best = ml.loc[ml.valid_mae.idxmin(), "model"]

    model = candidates()[best].fit(tr[FEATURES], tr.demand_est)
    va_ok = va[va.stockout_flag == 0]
    resid = va_ok.units_sold - predict(best, model, va_ok)
    sigma = resid.groupby(va_ok.item_id).std().clip(lower=3).to_dict()  # per-item uncertainty

    hold = te.copy()
    hold["prediction"] = predict(best, model, te)
    hold["baseline"] = te.lag_week
    hold["abs_error"] = (hold.prediction - hold.units_sold).abs()
    hold[["service_date", "item_id", "day_type", "event_flag", "units_sold", "stockout_flag",
          "baseline", "prediction", "abs_error"]].round({"prediction": 2, "abs_error": 2}).to_csv(REPORTS / "holdout_errors.csv", index=False)
    scored = hold[hold.stockout_flag == 0]
    scored.groupby("item_id").abs_error.mean().round(2).to_csv(REPORTS / "mae_by_item.csv")
    scored.groupby("day_type").abs_error.mean().round(2).to_csv(REPORTS / "mae_by_day_type.csv")
    results.to_csv(REPORTS / "results_table.csv", index=False)

    # final model uses all data, so tomorrow's forecast sees the latest days
    final = candidates()[best].fit(data[FEATURES], data.demand_est)
    MODELS.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bundle = {"model": final, "name": best, "sigma": sigma, "version": stamp}
    joblib.dump(bundle, MODELS / f"model_{stamp}.joblib")
    joblib.dump(bundle, MODELS / "latest.joblib")
    with open(REPORTS / "experiment_log.jsonl", "a") as f:
        f.write(json.dumps({"time": stamp, "seed": SEED, "chosen": best, "features": FEATURES,
                            "train_rows": len(tr), "valid_rows": len(va), "holdout_rows": len(te)}) + "\n")
    return bundle, results
