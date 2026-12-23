# SportFuel

Meals built around an athlete's real training session.
GenHacks 2026, track: Healthcare & Environmental.

## How it works
1. **Effort Agent** turns the session into carb, protein, fat and water targets.
2. **Nutrition Agent** builds a plate with portions from a local food table.
3. **Guardian Agent** rejects allergens, unknown allergen data and too few carbs before exercise.
4. **World Model** (NetworkX graph) estimates the next 24 hours.
5. **Feedback** stored in SQLite adjusts the next meal.

The agents are deterministic Python modules (rules and search), not language models.

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Test
    pip install -r requirements-dev.txt
    pytest

## Limits
Educational prototype, not medical advice. Food values are approximate (per 100 g) and
should be checked against a reference such as CIQUAL (ANSES). Allergen tags cover only the
main ingredient, not traces or brand recipes. Feedback is keyed by name, without accounts.

## Tools used
Python, Streamlit, NetworkX, Pydantic, Pandas, Plotly, SQLite, pytest.
AI assistance: Claude (Anthropic) was used to generate code and documentation.
