"""Seeded SYNTHETIC canteen data. These are not real observations."""
import numpy as np
import pandas as pd
from .config import ITEMS, RAW, SEED

HOLIDAYS = {"2026-08-15", "2026-09-04", "2026-10-02", "2026-10-20", "2026-11-09"}
CLOSURES = {"2026-10-19"}
SURPRISE = "2026-11-18"  # unplanned rush

def generate(path=RAW, seed=SEED):
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2026-08-03", "2026-12-10")
    dates = dates[dates.dayofweek < 6]  # Monday to Saturday
    events = set(rng.choice(len(dates), 14, replace=False))
    rows = []
    for i, d in enumerate(dates):
        day = str(d.date())
        exam = "2026-09-14" <= day <= "2026-09-19" or "2026-11-23" <= day <= "2026-11-28"
        day_type = "holiday" if day in HOLIDAYS else "exam" if exam else "working"
        closed = int(day in CLOSURES)
        event = int(i in events and day_type == "working")
        for item, (_, slot, base, *_rest, band) in ITEMS.items():
            mult = 1.0
            if item == "chicken_biryani" and d.dayofweek == 4: mult *= 1.35
            if d.dayofweek == 5: mult *= 0.7
            if event: mult *= 1.25
            if day_type == "exam": mult *= 0.75 if slot == "snacks" else 0.9
            if day_type == "holiday": mult *= 0.4
            if day == SURPRISE: mult *= 1.5
            demand = 0 if closed else int(rng.poisson(max(base * mult * rng.normal(1, 0.08), 1)))
            prepared = 0 if closed else int(round(base * (0.75 if d.dayofweek == 5 else 1.08)
                                                  * rng.normal(1, 0.07) * (0.5 if day_type == "holiday" else 1)))
            sold = min(prepared, demand)
            out = int(not closed and demand >= prepared)
            when = ("snacks" == slot and "17:00" or "13:15") if out else ""
            rows.append([day, slot, item, prepared, sold, prepared - sold, band, event,
                         day_type, out, when, closed, "synthetic"])
    cols = ["service_date", "meal_slot", "item_id", "units_prepared", "units_sold", "leftover_units",
            "price_band", "event_flag", "day_type", "stockout_flag", "stockout_time", "closure_flag", "data_source"]
    df = pd.DataFrame(rows, columns=cols)
    # deliberately inject data problems so the cleaning step has something to catch
    idx = rng.choice(df.index[df.closure_flag == 0], 8, replace=False)
    df["leftover_units"] = df["leftover_units"].astype(float)
    df.loc[idx[:5], "leftover_units"] = np.nan
    df.loc[idx[5:], "leftover_units"] += 3
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return df

if __name__ == "__main__":
    print(len(generate()), "synthetic rows written")
