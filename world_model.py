"""World Model simplifié : un graphe (NetworkX) relie séance, repas et état du sportif.

Les valeurs sont des estimations pédagogiques, pas des mesures physiologiques.
"""
import networkx as nx
import pandas as pd

from models import Meal, Profile, Session

# Hypothèses : trois repas ordinaires (avec boisson), heures après le repas proposé
OTHER_MEAL_HOURS = (5, 10, 21)

INTENSITY = {"low": 0.6, "moderate": 1.0, "high": 1.4}


def build_graph(profile: Profile, session: Session) -> nx.DiGraph:
    """Le poids d'une arête = effet (en points sur 100) d'une unité de la source."""
    w = profile.weight_kg
    g = nx.DiGraph()
    g.add_edge("carbs", "Glycogen", weight=100 / (8 * w))
    g.add_edge("protein", "Muscle repair", weight=100 / (1.6 * w))
    g.add_edge("water", "Hydration", weight=100 / (40 * w))

    k = INTENSITY[session.intensity]
    drain = {  # perte par heure de séance
        "endurance": {"Glycogen": 25, "Muscle repair": 8, "Hydration": 18},
        "strength": {"Glycogen": 18, "Muscle repair": 20, "Hydration": 10},
        "recovery": {"Glycogen": 6, "Muscle repair": 0, "Hydration": 6},
    }[session.kind]
    for state, loss in drain.items():
        g.add_edge("session", state, weight=-loss * k)
    return g


def simulate(profile: Profile, session: Session, meal: Meal, water_ml: float) -> pd.DataFrame:
    """État estimé heure par heure sur 24 h, à partir du repas."""
    g = build_graph(profile, session)
    state = {"Glycogen": 60.0, "Muscle repair": 60.0, "Hydration": 70.0}
    hours = session.duration_min / 60
    start = session.hours_before if session.timing == "pre" else 0.0

    if session.timing == "post":  # la séance vient d'avoir lieu
        for s in state:
            state[s] = max(state[s] + g["session"][s]["weight"] * hours, 0)

    intake = {"carbs": meal.carbs, "protein": meal.protein, "water": water_ml}
    rows = [{"hour": 0, **state}]
    for h in range(1, 25):
        w = profile.weight_kg
        other = {"carbs": w, "protein": 0.3 * w, "water": 10 * w}
        eaten = [intake] if h <= 3 else []  # absorption sur environ 3 heures
        eaten += [other for start_h in OTHER_MEAL_HOURS if start_h < h <= start_h + 3]
        for portion in eaten:
            for source, amount in portion.items():
                for target in g.successors(source):
                    state[target] += g[source][target]["weight"] * amount / 3
        if session.timing == "pre":
            overlap = max(0, min(h, start + hours) - max(h - 1, start))
            for s in state:
                state[s] += g["session"][s]["weight"] * overlap
        state["Glycogen"] -= 0.8
        state["Muscle repair"] -= 0.4
        state["Hydration"] -= 1.0
        state = {s: min(max(v, 0), 100) for s, v in state.items()}
        rows.append({"hour": h, **state})
    return pd.DataFrame(rows)
