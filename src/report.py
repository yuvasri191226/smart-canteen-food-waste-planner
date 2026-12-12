"""EDA figures and a policy simulation on holdout days using realised sales."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from .config import REPORTS, ITEMS, load_costs
from . import decide

def figures(df):
    out = REPORTS / "figures"; out.mkdir(parents=True, exist_ok=True)
    d = df[df.closure_flag == 0]
    def save(ax, title, ylabel, name):
        ax.set_title(title + " (synthetic data)"); ax.set_ylabel(ylabel); ax.set_xlabel("")
        plt.tight_layout(); plt.savefig(out / name, dpi=130); plt.close()
    wk = d.groupby(d.service_date.dt.dayofweek).units_sold.mean()
    wk.index = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    save(wk.plot.bar(figsize=(7, 3.5), color="#5A17B5", rot=0), "Average units sold by weekday", "units per item", "weekday.png")
    ev = d[d.day_type == "working"].groupby("event_flag").units_sold.mean()
    ev.index = ["No event", "Event"]
    save(ev.plot.bar(figsize=(7, 3.5), color="#C026D3", rot=0), "Event effect on working days", "units per item", "event.png")
    so = d.groupby("item_id").stockout_flag.mean() * 100
    save(so.plot.bar(figsize=(7, 3.5), color="#0A6F56", rot=20), "Stock-out rate by item", "% of days", "stockout.png")
    h = pd.read_csv(REPORTS / "holdout_errors.csv", parse_dates=["service_date"])
    t = h.groupby("service_date")[["units_sold", "baseline", "prediction"]].sum()
    save(t.plot(figsize=(7, 3.5)), "Holdout: sales vs baseline vs model (all items)", "units", "holdout.png")

def simulate(df, bundle):
    """Replay holdout days. Stock-out days are skipped because true demand is unknown."""
    h = pd.read_csv(REPORTS / "holdout_errors.csv", parse_dates=["service_date"])
    costs, sigma = load_costs(), bundle["sigma"]
    totals = {k: [0.0, 0.0] for k in ["Same as last week", "Forecast only", "Forecast + safety rule"]}
    from statistics import NormalDist
    for _, r in h[h.stockout_flag == 0].iterrows():
        c = costs.loc[r.item_id]
        w, s = c.unit_cost, (c.price - c.unit_cost) * c.penalty_multiplier
        safe = r.prediction + NormalDist().inv_cdf(min(max(s / (s + w), .02), .98)) * sigma[r.item_id]
        for name, q in zip(totals, [r.baseline, r.prediction, safe]):
            q = round(q)
            totals[name][0] += max(q - r.units_sold, 0) * w
            totals[name][1] += max(r.units_sold - q, 0) * s
    t = pd.DataFrame(totals, index=["waste_cost", "lost_sales_cost"]).T.round()
    t["total"] = t.sum(axis=1)
    t.to_csv(REPORTS / "policy_simulation.csv")
    return t
