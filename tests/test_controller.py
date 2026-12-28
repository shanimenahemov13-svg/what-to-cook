import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import controller as c
import model as m

T = date(2027, 1, 1)
R, L = m.load_recipes(), m.load_recipe_ingredients()


def pantry(**days):
    return {k: T + timedelta(days=v) for k, v in days.items()}


def test_score_formula():
    assert c.score_recipe({"a", "b"}, {"a", "b"}, set()) == 100
    assert c.score_recipe({"a", "b"}, {"a"}, {"a"}) == 65
    assert c.score_recipe({"a", "b"}, {"a", "z"}, {"z"}) == 35


def test_expired_is_ignored():
    assert c.recommend(pantry(ביצים=-1), R, L, today=T) == []


def test_status_edges():
    assert [c.item_status(T + timedelta(days=d), T) for d in (-1, 0, 4, 5)] == \
        ["פג תוקף", "להשתמש בקרוב", "להשתמש בקרוב", "תקין"]


def test_tie_goes_to_recipe_using_more_ingredients():
    p = pantry(ביצים=20, עגבניות=2, בצל=20, שום=30, פלפל=5)
    r = c.recommend(p, R, L, today=T)
    assert [(x["name"], x["score"]) for x in r[:2]] == \
        [("שקשוקה", 100), ("חביתת ירק", 100)]


def test_filters():
    p = pantry(עוף=2, בצל=20, אורז=99, גזר=9, ביצים=9, עגבניות=3)
    for r in c.recommend(p, R, L, 30, True, 1, T):
        assert r["vegetarian"] and r["minutes"] <= 30 and len(r["missing"]) <= 1


def test_difficulty_filter():
    p = pantry(ביצים=20, עגבניות=20, בצל=20, שום=30, פלפל=20)
    for level in ("קל", "בינוני", "מאתגר"):
        found = c.recommend(p, R, L, today=T, difficulty=level)
        assert found and all(r["difficulty"] == level for r in found)


def test_shopping_list_merges_and_sorts():
    results = [{"name": "א", "missing": ["פסטה"]},
               {"name": "ב", "missing": ["בצל", "פסטה"]}]
    assert c.shopping_list(results) == [("פסטה", ["א", "ב"]), ("בצל", ["ב"])]


def test_every_ingredient_gives_recipes():
    for name in m.load_ingredients()["name"]:
        assert c.recommend({name: T + timedelta(days=9)}, R, L, 60, False, 2, T), name


def test_every_recipe_is_full():
    for r in R.to_dict("records"):
        assert "," in r["quantities"] and " / " in r["steps"], r["name"]
