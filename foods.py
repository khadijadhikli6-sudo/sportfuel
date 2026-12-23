"""Chargement de la base d'aliments et calcul des nutriments d'un repas."""
from pathlib import Path

import pandas as pd

from models import Item, Meal

NUTRIENTS = ["carbs", "protein", "fat", "fiber", "sugar", "sodium_mg"]
DATA = Path(__file__).parent / "data" / "foods.csv"


def load_foods(path=DATA) -> dict:
    df = pd.read_csv(path, keep_default_na=False)
    return {row["name"]: row for row in df.to_dict("records")}


def build_meal(portions: dict, foods: dict) -> Meal:
    """portions = {nom de l'aliment: grammes}. Les valeurs du CSV sont pour 100 g."""
    totals = {n: sum(foods[f][n] * g / 100 for f, g in portions.items()) for n in NUTRIENTS}
    items = [Item(name=f, grams=g) for f, g in portions.items()]
    return Meal(items=items, **totals)
