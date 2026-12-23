"""Habillage visuel : bannière, cartes d'objectifs et cartes d'aliments."""
import streamlit as st

CSS = """<style>
.block-container{padding-top:3rem}
.hero{background:linear-gradient(120deg,#0E2A30,#0F6B5C 70%,#2FA88F);border-radius:22px;padding:34px 38px;color:#fff}
.hero h1{color:#fff;margin:0;padding:0;font-size:2.5rem}.hero p{margin:8px 0 0;opacity:.85}
.chip{display:inline-block;background:#C6F25C;color:#0E2A30;border-radius:99px;padding:3px 14px;margin:16px 8px 0 0;font-weight:600}
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));margin-bottom:8px}
.card{background:#fff;border-radius:16px;padding:18px;box-shadow:0 6px 20px #0e2a3014;border-top:5px solid var(--c)}
.card b{display:block;font-size:2rem}.card small{color:#5d7176}
.card h4{margin:0;padding:0;font-size:1.05rem}
.bar{display:flex;height:8px;border-radius:9px;overflow:hidden;margin:12px 0 6px}
</style>"""


def hero(session):
    chips = [session.kind.title(), f"{session.intensity.title()} intensity",
             f"{session.duration_min} min",
             "Before training" if session.timing == "pre" else "After training"]
    st.html(CSS + '<div class="hero"><h1>Fuel the session you are actually doing</h1>'
            '<p>Educational prototype, not medical advice. Check food labels if you have an allergy.</p>'
            + "".join(f'<span class="chip">{c}</span>' for c in chips) + "</div>")


def _grid(cards):
    st.html('<div class="grid">' + "".join(cards) + "</div>")


def targets(needs):
    data = [("Carbs", needs.carbs, "g", "Main fuel", "#0F6B5C"),
            ("Protein", needs.protein, "g", "Muscle repair", "#F08A4B"),
            ("Fat", needs.fat, "g", "Lower before training", "#4C78C9"),
            ("Water with this meal", needs.water_ml, "ml", "Hydration", "#2FB6D6")]
    _grid(f'<div class="card" style="--c:{c}">{n}<b>{v:.0f} {u}</b><small>{why}</small></div>'
          for n, v, u, why, c in data)


def plate(rows):
    cards = []
    for r in rows:
        parts = (4 * r["Carbs (g)"], 4 * r["Protein (g)"], 9 * r["Fat (g)"])
        total = sum(parts) or 1
        bar = "".join(f'<i style="width:{100 * p / total:.0f}%;background:{c}"></i>'
                      for p, c in zip(parts, ("#0F6B5C", "#F08A4B", "#4C78C9")))
        cards.append(f'<div class="card" style="--c:#C6F25C"><h4>{r["Food"]}</h4>'
                     f'<b>{r["Grams"]} g</b><small>{r["Role"]}</small><div class="bar">{bar}</div>'
                     f'<small>{r["kcal"]} kcal, fiber {r["Fiber (g)"]} g</small></div>')
    _grid(cards)
    st.caption("Bar colors: green carbs, orange protein, blue fat.")
