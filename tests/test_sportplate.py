import itertools

import pytest

from agents.effort import compute_needs
from foods import build_meal, load_foods
from guardian import audit
from memory import learned_adjustments, save_feedback
from models import ALLERGENS, Profile, Session
from planner import plan
from world_model import simulate

FOODS = load_foods()


def make(kind="endurance", timing="pre", duration=90, intensity="moderate", hours=3):
    return Session(kind=kind, intensity=intensity, duration_min=duration,
                   timing=timing, hours_before=hours)


def test_endurance_needs_more_carbs_than_recovery():
    p = Profile(weight_kg=70)
    assert compute_needs(p, make()).carbs > compute_needs(p, make("recovery")).carbs


@pytest.mark.parametrize("allergen", ALLERGENS)
def test_no_approved_meal_contains_declared_allergen(allergen):
    p = Profile(weight_kg=70, allergies=[allergen])
    for kind, timing in itertools.product(["endurance", "strength", "recovery"], ["pre", "post"]):
        _, meal, _, _ = plan(p, make(kind, timing), FOODS)
        assert meal is not None
        for item in meal.items:
            assert allergen not in FOODS[item.name]["allergens"].split("|")


@pytest.mark.parametrize("weight", [45, 70, 110])
def test_a_meal_is_found_for_every_session(weight):
    p = Profile(weight_kg=weight)
    for kind, timing, level in itertools.product(
            ["endurance", "strength", "recovery"], ["pre", "post"], ["low", "moderate", "high"]):
        assert plan(p, make(kind, timing, intensity=level), FOODS)[1] is not None


def test_guardian_blocks_low_carb_and_allergen():
    p = Profile(weight_kg=70, allergies=["nuts"])
    s = make()
    meal = build_meal({"Chicken breast (cooked)": 150, "Almonds": 20}, FOODS)
    blocks = " ".join(audit(meal, compute_needs(p, s), s, p, FOODS).blocks)
    assert "nuts" in blocks and "carbs" in blocks


def test_guardian_blocks_missing_allergen_info():
    foods = {**FOODS, "Mystery": {**FOODS["Banana"], "allergens": ""}}
    p, s = Profile(weight_kg=70), make("recovery", "post")
    meal = build_meal({"Mystery": 100}, foods)
    assert not audit(meal, compute_needs(p, s), s, p, foods).approved


def test_feedback_changes_next_meal(tmp_path):
    db = tmp_path / "t.db"
    p, s = Profile(weight_kg=70), make("strength", "post")
    _, first, _, _ = plan(p, s, FOODS)
    save_feedback("a", "strength", "post", [i.name for i in first.items], "bad", "good", db=db)
    factor, disliked, count = learned_adjustments("a", "strength", "post", db=db)
    assert (factor, count) == (0.9, 1)
    _, second, _, _ = plan(p, s, FOODS, factor, disliked)
    assert [i.name for i in second.items] != [i.name for i in first.items]


def test_different_meals_give_different_curves():
    p, s = Profile(weight_kg=70), make()
    low = build_meal({"Zucchini (cooked)": 100}, FOODS)
    high = build_meal({"White rice (cooked)": 400}, FOODS)
    assert (simulate(p, s, high, 350)["Glycogen"].sum()
            > simulate(p, s, low, 350)["Glycogen"].sum())
