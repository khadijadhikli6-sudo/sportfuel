"""Orchestration : Effort -> Nutrition -> Guardian."""
from agents.effort import compute_needs
from agents.nutrition import propose_meals
from guardian import audit


def plan(profile, session, foods, factor=1.0, disliked=frozenset()):
    """Renvoie (besoins, repas approuvé ou None, verdict, repas rejetés)."""
    needs = compute_needs(profile, session)
    if session.long_effort and session.timing == "pre":
        factor = max(factor, 1.0)  # la sécurité passe avant l'apprentissage
    rejected = []
    for meal in propose_meals(profile, needs, foods, factor, disliked):
        verdict = audit(meal, needs, session, profile, foods)
        if verdict.approved:
            return needs, meal, verdict, rejected
        rejected.append((meal, verdict))
    return needs, None, None, rejected
