"""Agent Nutrition : compose des repas concrets et calcule les portions."""
from itertools import product

from foods import build_meal
from models import Meal, Needs, Profile


def is_allowed(food: dict, allergies: list) -> bool:
    """Un aliment sans information sur les allergènes est écarté."""
    tags = str(food["allergens"]).strip()
    return bool(tags) and not set(tags.split("|")) & set(allergies)


def _clip(value: float, food: dict) -> float:
    """Arrondit à 5 g et reste dans les portions réalistes."""
    return float(min(max(5 * round(value / 5), food["min_g"]), food["max_g"]))


def _compose(carb, protein, veg, needs: Needs, foods: dict, factor: float) -> Meal:
    c, p, v = foods[carb], foods[protein], foods[veg]
    portions = {veg: _clip(150, v)}

    # Protéines : on retire ce qu'apportent déjà les féculents
    from_carb = needs.carbs / c["carbs"] * c["protein"]
    remaining = max(needs.protein - from_carb, needs.protein * 0.5)
    portions[protein] = _clip(remaining / p["protein"] * 100, p)

    # Glucides : on complète ce qui manque avec le féculent
    other = sum(foods[f]["carbs"] * g / 100 for f, g in portions.items())
    target = max(needs.carbs - other, 0) * factor
    portions[carb] = _clip(target / c["carbs"] * 100, c)

    # Si le féculent atteint sa portion maximale, on ajoute des compléments
    missing = target - c["carbs"] * portions[carb] / 100
    for side in ("Orange juice", "Applesauce", "Dates"):
        if missing <= 15:
            break
        portions[side] = _clip(missing / foods[side]["carbs"] * 100, foods[side])
        missing -= foods[side]["carbs"] * portions[side] / 100

    # Matières grasses
    fat_now = sum(foods[f]["fat"] * g / 100 for f, g in portions.items())
    if needs.fat - fat_now >= 5:
        portions["Olive oil"] = _clip(needs.fat - fat_now, foods["Olive oil"])

    return build_meal(portions, foods)


def propose_meals(profile: Profile, needs: Needs, foods: dict,
                  factor: float = 1.0, disliked: frozenset = frozenset(),
                  limit: int = 50) -> list:
    """Renvoie les repas candidats, du meilleur au moins bon."""
    by_role = {
        role: [n for n, f in foods.items()
               if f["role"] == role and is_allowed(f, profile.allergies)]
        for role in ("carb", "protein", "produce")
    }
    scored = []
    for combo in product(by_role["carb"], by_role["protein"], by_role["produce"]):
        meal = _compose(*combo, needs, foods, factor)
        score = (
            abs(meal.carbs - needs.carbs * factor) / needs.carbs * 2
            + abs(meal.protein - needs.protein) / needs.protein
            + max(meal.fiber - needs.fiber_max, 0) / needs.fiber_max
            + max(meal.sodium_mg - needs.sodium_max_mg, 0) / needs.sodium_max_mg
            + max(meal.sugar - 35, 0) / 35  # évite les repas trop sucrés
            + 0.5 * len(disliked & set(combo))  # aliments mal digérés
        )
        scored.append((score, combo, meal))
    scored.sort(key=lambda x: (x[0], x[1]))
    return [meal for _, _, meal in scored[:limit]]
