"""Schema checks, reconciliation (prepared = sold + leftover) and cleaning log."""
import pandas as pd
from .config import RAW, PROCESSED, REPORTS

REQUIRED = ["service_date", "meal_slot", "item_id", "units_prepared", "units_sold",
            "leftover_units", "price_band", "event_flag", "day_type"]

def clean(df: pd.DataFrame):
    """Return (clean_df, log_df). The input is never modified."""
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    df = df.copy()
    df["service_date"] = pd.to_datetime(df["service_date"], errors="raise")
    for c in ["units_prepared", "units_sold", "leftover_units"]:
        df[c] = pd.to_numeric(df[c], errors="raise")
    if (df[["units_prepared", "units_sold"]].isna().any().any()):
        raise ValueError("units_prepared and units_sold cannot be blank")
    if (df[["units_prepared", "units_sold", "leftover_units"]] < 0).any().any():
        raise ValueError("Quantities cannot be negative")
    if (df.units_sold > df.units_prepared).any():
        raise ValueError("units_sold cannot be more than units_prepared")
    if df.duplicated(["service_date", "meal_slot", "item_id"]).any():
        raise ValueError("Duplicate rows for the same date, slot and item")
    log = []
    for i, r in df.iterrows():
        expected = r.units_prepared - r.units_sold
        if pd.isna(r.leftover_units):
            log.append((i, r.service_date.date(), r.item_id, "missing leftover", "", expected))
        elif r.leftover_units != expected:
            log.append((i, r.service_date.date(), r.item_id, "reconciliation mismatch", r.leftover_units, expected))
    df["reconciled_ok"] = df.leftover_units == (df.units_prepared - df.units_sold)
    df["leftover_units"] = df.units_prepared - df.units_sold
    if "closure_flag" not in df: df["closure_flag"] = 0
    df["stockout_flag"] = ((df.leftover_units == 0) & (df.units_prepared > 0)).astype(int)
    log = pd.DataFrame(log, columns=["row", "service_date", "item_id", "issue", "raw_value", "corrected_value"])
    return df.sort_values(["item_id", "service_date"]).reset_index(drop=True), log

def run():
    df, log = clean(pd.read_csv(RAW))
    PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED, index=False)
    log.to_csv(REPORTS / "cleaning_log.csv", index=False)
    return df, log
