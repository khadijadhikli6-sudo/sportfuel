# SportFuel

**Meals built around an athlete's real training session.**

GenHacks 2026, track: Healthcare & Environmental

**[Open the live demo](https://sportfuel.streamlit.app)**

![SportFuel interface](screenshot.png)

## The problem

What an athlete needs from a meal depends on the session, body weight, goal and allergies. SportFuel turns these inputs into a suggested plate and shows how it was checked.

## How it works

1. **Needs Estimator** turns the session into carb, protein, fat and water targets.
2. **Meal Planner** builds a plate with portions from a local food table.
3. **Safety Checker** rejects allergens, unknown allergen data and too few carbs before exercise.
4. **World Model** (NetworkX graph) simulates glycogen, muscle repair and hydration over 24 hours.
5. **Feedback** stored in SQLite adjusts the next meal.

The agents are deterministic Python modules (rules and search), not language models.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Test

```bash
pip install -r requirements-dev.txt
pytest
```

## Tech stack

Python, Streamlit, NetworkX, Pydantic, Pandas, Plotly, SQLite, pytest.

## Team

- Khadija Dhikli
- Safae Elouarit
