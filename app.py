"""Interface Streamlit de SportFuel. Lancer avec : streamlit run app.py"""
import pandas as pd
import streamlit as st

import charts
import ui

from foods import build_meal, load_foods
from guardian import audit
from memory import learned_adjustments, save_feedback
from models import ALLERGENS, Profile, Session
from planner import plan
from world_model import simulate

st.set_page_config(page_title="SportFuel", page_icon="assets/logo.svg", layout="wide")
foods = load_foods()

st.logo("assets/logo.svg", size="large")
ROLES = {"carb": "Main energy source", "protein": "Muscle repair", "produce": "Fiber and micronutrients"}
FIXES = {"allergen": "Remove this food or swap it for one without the allergen.",
         "carbs": "Add rice, pasta or potatoes, or increase the portion.",
         "fiber": "Reduce vegetables or whole grains, or eat earlier.",
         "sugar": "Swap juice or dates for a starchy food.",
         "protein": "Add a protein food.",
         "sodium": "Choose a less salty food."}


def show_verdict(result):
    for level, messages in ((st.error, result.blocks), (st.warning, result.warnings)):
        for msg in messages:
            fix = next((v for k, v in FIXES.items() if k in msg.lower()), "Check the food label.")
            level(f"{msg} Suggestion: {fix}")


def food_table(meal):
    rows = []
    for i in meal.items:
        f, x = foods[i.name], i.grams / 100
        rows.append({"Food": i.name, "Grams": round(i.grams),
                     "kcal": round((4 * f["carbs"] + 4 * f["protein"] + 9 * f["fat"]) * x),
                     "Carbs (g)": round(f["carbs"] * x, 1), "Protein (g)": round(f["protein"] * x, 1),
                     "Fat (g)": round(f["fat"] * x, 1), "Fiber (g)": round(f["fiber"] * x, 1),
                     "Role": ROLES.get(f["role"], "Complement")})
    return pd.DataFrame(rows)


with st.sidebar:
    st.header("Athlete")
    name = st.text_input("Name", "athlete")
    weight = st.number_input("Weight (kg)", 35, 200, 70)
    goal = st.selectbox("Goal", ["endurance", "muscle_gain", "cut"],
                        format_func=lambda x: x.replace("_", " ").title())
    allergies = st.multiselect("Allergies / intolerances", ALLERGENS)

    st.header("Today's session")
    kind = st.selectbox("Type", ["endurance", "strength", "recovery"], format_func=str.title)
    intensity = st.select_slider("Intensity", ["low", "moderate", "high"], "moderate")
    duration = st.slider("Duration (min)", 10, 240, 90, 5)
    timing = st.radio("This meal is", ["pre", "post"], horizontal=True,
                      format_func=lambda x: "Before" if x == "pre" else "After")
    hours = st.slider("Hours before the session", 0.5, 14.0, 3.0, 0.5) if timing == "pre" else 3.0

profile = Profile(name=name, weight_kg=weight, goal=goal, allergies=allergies)
session = Session(kind=kind, intensity=intensity, duration_min=duration,
                  timing=timing, hours_before=hours)

ui.hero(session)

factor, disliked, count = learned_adjustments(name, kind, timing)
needs, meal, verdict, rejected = plan(profile, session, foods, factor, disliked)

st.subheader("Your targets for this meal")
ui.targets(needs)

with st.expander("How these targets are calculated"):
    w = profile.weight_kg
    for label, value, unit in (("Carbs", needs.carbs, "g"), ("Protein", needs.protein, "g"),
                               ("Fat", needs.fat, "g"), ("Water", needs.water_ml, "ml")):
        st.write(f"{label}: {value:.0f} {unit}, about {value / w:.2f} {unit} per kg of body weight")
    st.write("Before exercise, the joint ACSM, Academy of Nutrition and Dietetics and Dietitians "
             "of Canada position stand (2016) suggests 1 to 4 g of carbs per kg, 1 to 4 hours ahead, "
             "and 5 to 10 ml of fluid per kg, 2 to 4 hours ahead. The exact values by session, "
             "fat targets and post-session water are simplifications made for this prototype.")

plate_tab, chart_tab, day_tab = st.tabs(["Your plate", "Nutrition charts", "Next 24 hours"])
with plate_tab:
    if rejected:
        with st.expander(f"Guardian rejected {len(rejected)} proposal(s)"):
            for bad, why in rejected[:3]:
                st.write(", ".join(i.name for i in bad.items) + ": " + " ".join(why.blocks))
    if meal is None:
        st.error("No safe meal found. Try more time before the session or ask a nutrition professional.")
        st.stop()
    st.success("Approved by the Guardian with warnings" if verdict.warnings
               else "Approved by the Guardian")
    show_verdict(verdict)
    if count:
        st.info(f"Learned from {count} feedback(s): carb portion x{factor:.2f}"
                + (f", avoiding when possible: {', '.join(sorted(disliked))}" if disliked else ""))
    table = food_table(meal)
    ui.plate(table.to_dict("records"))
    with st.expander("Detailed table"):
        st.dataframe(table, hide_index=True, width="stretch")
    st.write(f"**{meal.kcal:.0f} kcal**, {meal.fiber:.1f} g fiber "
             f"(limit {needs.fiber_max:.0f} g)")
with chart_tab:
    left, right = st.columns(2)
    left.plotly_chart(charts.target_vs_plate(needs, meal), width="stretch")
    right.plotly_chart(charts.macro_split(meal), width="stretch")
    st.plotly_chart(charts.by_food(table), width="stretch")
with day_tab:
    curve = simulate(profile, session, meal, needs.water_ml)
    st.plotly_chart(charts.day_curve(curve, session), width="stretch",
                    config={"displayModeBar": False})
    st.caption("Simplified educational estimate, not a physiological measurement. "
               "Assumes three other ordinary meals with drinks, 5, 10 and 21 hours after this one.")

st.subheader("How did it go?")
with st.form("feedback"):
    digestion = st.radio("Digestion", ["good", "bad"], horizontal=True, format_func=str.title)
    energy = st.radio("Energy", ["good", "low"], horizontal=True, format_func=str.title)
    if st.form_submit_button("Save and adapt my next meal"):
        save_feedback(name, kind, timing, [i.name for i in meal.items], digestion, energy)
        st.rerun()

with st.expander("Test the Guardian with your own plate"):
    picked = st.multiselect("Foods", list(foods), ["Chicken breast (cooked)", "Zucchini (cooked)",
                                                   "Almonds"])
    if picked:
        custom = build_meal({f: float(foods[f]["min_g"]) for f in picked}, foods)
        result = audit(custom, needs, session, profile, foods)
        if result.approved:
            st.success("Approved")
        st.dataframe(food_table(custom), hide_index=True, width="stretch")
        show_verdict(result)
