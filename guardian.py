"""Guardian Agent : vérifie chaque repas avant affichage.

Il ne fait pas confiance à l'Agent Nutrition : il recontrôle tout.
"""
from models import Meal, Needs, Profile, Session, Verdict


def audit(meal: Meal, needs: Needs, session: Session, profile: Profile, foods: dict) -> Verdict:
    blocks, warnings = [], []

    for item in meal.items:
        tags = str(foods[item.name]["allergens"]).strip()
        if not tags:
            blocks.append(f"{item.name}: allergen information is missing.")
            continue
        for allergen in set(tags.split("|")) & set(profile.allergies):
            blocks.append(f"{item.name} contains a declared allergen: {allergen}.")

    if session.timing == "pre":
        minimum = 0.8 if session.long_effort else 0.5
        if meal.carbs < minimum * needs.carbs:
            blocks.append(
                f"Not enough carbs before this session: {meal.carbs:.0f} g "
                f"(minimum {minimum * needs.carbs:.0f} g)."
            )
        if meal.fiber > needs.fiber_max:
            warnings.append(f"High fiber ({meal.fiber:.0f} g): digestion risk before exercise.")
        if session.hours_before > 2 and meal.sugar > 40:
            warnings.append(f"High sugar ({meal.sugar:.0f} g) far from the session.")
    elif session.kind == "recovery" and meal.sugar > 40:
        warnings.append(f"High sugar ({meal.sugar:.0f} g) on a recovery day.")

    if meal.protein < 0.7 * needs.protein:
        warnings.append(f"Low protein: {meal.protein:.0f} g for a target of {needs.protein:.0f} g.")
    if meal.sodium_mg > needs.sodium_max_mg:
        warnings.append(f"High sodium: {meal.sodium_mg:.0f} mg.")

    return Verdict(blocks=blocks, warnings=warnings)
