"""Shared paths and item settings. All costs are ASSUMED demo values."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/canteen_synthetic.csv"
PROCESSED = ROOT / "data/processed/item_ledger.csv"
COSTS = ROOT / "data/cost_sheet.csv"
OVERRIDES = ROOT / "data/override_log.csv"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
SEED = 42

# item_id: name, meal_slot, base demand, unit_cost, price, shelf_life_hours, price_band
ITEMS = {
    "veg_meals": ("Veg meals", "lunch", 120, 35, 60, 4, "medium"),
    "chicken_biryani": ("Chicken biryani", "lunch", 80, 60, 100, 4, "high"),
    "variety_rice": ("Variety rice", "lunch", 60, 22, 40, 4, "low"),
    "curd_rice": ("Curd rice", "lunch", 45, 18, 30, 3, "low"),
    "veg_puff": ("Veg puff", "snacks", 55, 10, 18, 6, "low"),
    "samosa": ("Samosa", "snacks", 70, 7, 12, 4, "low"),
}
# Assumed ingredient quantity per plate (grams), for the shopping list
INGREDIENTS = {
    "veg_meals": {"rice": 150, "dal": 40, "vegetables": 120},
    "chicken_biryani": {"rice": 120, "chicken": 100, "onion": 50},
    "variety_rice": {"rice": 120, "vegetables": 40},
    "curd_rice": {"rice": 100, "curd": 120},
    "veg_puff": {"flour": 45, "vegetables": 35},
    "samosa": {"flour": 30, "potato": 50},
}

def load_costs() -> pd.DataFrame:
    if not COSTS.exists():
        pd.DataFrame([{"item_id": k, "unit_cost": v[3], "price": v[4], "penalty_multiplier": 1.0,
                       "shelf_life_hours": v[5]} for k, v in ITEMS.items()]).to_csv(COSTS, index=False)
    return pd.read_csv(COSTS).set_index("item_id")
