"""Continual Learning : les retours du sportif sont stockés dans SQLite."""
import sqlite3
from contextlib import closing

DB = "sportplate.db"


def _connect(db):
    con = sqlite3.connect(db)
    con.execute(
        "CREATE TABLE IF NOT EXISTS feedback ("
        "id INTEGER PRIMARY KEY, user TEXT, kind TEXT, timing TEXT,"
        "foods TEXT, digestion TEXT, energy TEXT)"
    )
    return con


def save_feedback(user, kind, timing, foods, digestion, energy, db=DB):
    with closing(_connect(db)) as con, con:
        con.execute(
            "INSERT INTO feedback (user, kind, timing, foods, digestion, energy) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user, kind, timing, "|".join(foods), digestion, energy),
        )


def learned_adjustments(user, kind, timing, db=DB):
    """Renvoie (facteur de portion des glucides, aliments mal digérés, nombre de retours)."""
    with closing(_connect(db)) as con:
        rows = con.execute(
            "SELECT foods, digestion, energy FROM feedback "
            "WHERE user = ? AND kind = ? AND timing = ? ORDER BY id",
            (user, kind, timing),
        ).fetchall()
    factor, disliked = 1.0, set()
    for foods, digestion, energy in rows:
        if digestion == "bad":
            factor -= 0.1
            disliked |= set(foods.split("|"))
        elif energy == "low":
            factor += 0.1
        if digestion == "good":
            disliked -= set(foods.split("|"))
    return round(min(max(factor, 0.8), 1.2), 2), frozenset(disliked), len(rows)
