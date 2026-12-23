"""Modèles de données partagés (validés par Pydantic)."""
from typing import Literal

from pydantic import BaseModel, Field

ALLERGENS = ["gluten", "milk", "egg", "fish", "peanut", "nuts", "soy", "sesame"]


class Profile(BaseModel):
    name: str = "athlete"
    weight_kg: float = Field(ge=35, le=200)
    goal: Literal["muscle_gain", "cut", "endurance"] = "endurance"
    allergies: list[str] = []


class Session(BaseModel):
    kind: Literal["strength", "endurance", "recovery"]
    intensity: Literal["low", "moderate", "high"]
    duration_min: int = Field(ge=10, le=360)
    timing: Literal["pre", "post"]  # repas avant ou après la séance
    hours_before: float = Field(default=3, ge=0.5, le=14)

    @property
    def long_effort(self) -> bool:
        return self.kind == "endurance" and self.duration_min >= 75


class Needs(BaseModel):
    carbs: float
    protein: float
    fat: float
    fiber_max: float
    sodium_max_mg: float
    water_ml: float


class Item(BaseModel):
    name: str
    grams: float = Field(gt=0)


class Meal(BaseModel):
    items: list[Item]
    carbs: float
    protein: float
    fat: float
    fiber: float
    sugar: float
    sodium_mg: float

    @property
    def kcal(self) -> float:
        return 4 * self.carbs + 4 * self.protein + 9 * self.fat


class Verdict(BaseModel):
    blocks: list[str] = []
    warnings: list[str] = []

    @property
    def approved(self) -> bool:
        return not self.blocks
