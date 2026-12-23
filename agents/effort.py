"""Agent Effort : traduit la séance en besoins pour le repas.

Repères simplifiés de nutrition sportive. Ce ne sont pas des conseils médicaux.
"""
from models import Needs, Profile, Session

# Glucides en g par kg de poids, selon le type de séance et l'intensité
CARBS_PER_KG = {
    "endurance": {"low": 1.0, "moderate": 1.5, "high": 2.0},
    "strength": {"low": 0.8, "moderate": 1.0, "high": 1.2},
    "recovery": {"low": 0.5, "moderate": 0.7, "high": 0.9},
}


def compute_needs(profile: Profile, session: Session) -> Needs:
    w = profile.weight_kg
    pre = session.timing == "pre"

    carbs_kg = CARBS_PER_KG[session.kind][session.intensity]
    if session.long_effort:
        carbs_kg += 0.5
    if pre:  # plus le repas est proche de l'effort, plus il doit être léger
        carbs_kg = min(carbs_kg, max(0.5, min(session.hours_before, 4)))
    if profile.goal == "cut" and not session.long_effort:
        carbs_kg *= 0.85

    protein_kg = 0.25 if pre else 0.3
    if profile.goal == "muscle_gain":
        protein_kg += 0.05

    return Needs(
        carbs=round(carbs_kg * w),
        protein=round(protein_kg * w),
        fat=round((0.2 if pre else 0.3) * w),
        fiber_max=(8 if session.hours_before < 3 else 12) if pre else 18,
        sodium_max_mg=800 if pre else 1000,
        water_ml=round(5 * w if pre else 5 * w + 6 * session.duration_min),
    )
