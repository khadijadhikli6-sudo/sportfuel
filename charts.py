"""Graphiques Plotly de l'interface."""
import pandas as pd
import plotly.express as px

COLORS = ["#0F6B5C", "#F08A4B", "#4C78C9"]


def _style(fig):
    return fig.update_layout(height=320, margin=dict(l=0, r=0, t=40, b=0),
                             paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                             legend_title_text="")


def target_vs_plate(needs, meal):
    df = pd.DataFrame({"Macro": ["Carbs", "Protein", "Fat"] * 2,
                       "Grams": [needs.carbs, needs.protein, needs.fat,
                                 meal.carbs, meal.protein, meal.fat],
                       "Source": ["Target"] * 3 + ["Plate"] * 3})
    return _style(px.bar(df, x="Macro", y="Grams", color="Source", barmode="group",
                         color_discrete_sequence=["#B7CFC9", COLORS[0]], title="Target and plate"))


def macro_split(meal):
    return _style(px.pie(names=["Carbs", "Protein", "Fat"], hole=0.65,
                         values=[4 * meal.carbs, 4 * meal.protein, 9 * meal.fat],
                         color_discrete_sequence=COLORS, title="Where the energy comes from"))


def by_food(table):
    return _style(px.bar(table, y="Food", x=["Carbs (g)", "Protein (g)", "Fat (g)"],
                         color_discrete_sequence=COLORS, title="What each food brings"))


def day_curve(curve, session):
    long = curve.melt("hour", var_name="State", value_name="Level (0-100)")
    fig = px.line(long, x="hour", y="Level (0-100)", color="State", range_y=[0, 105],
                  labels={"hour": "Hours after this meal"}, color_discrete_sequence=COLORS)
    if session.timing == "pre":
        start = session.hours_before
        fig.add_vrect(x0=start, x1=start + session.duration_min / 60, fillcolor="#F08A4B",
                      opacity=0.15, line_width=0, annotation_text="Session")
    return _style(fig)
