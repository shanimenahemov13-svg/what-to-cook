"""מריץ את האפליקציה עצמה (בלי דפדפן) ובודק את התרחישים שבמסמך."""
from datetime import date, timedelta
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "app.py")


def start():
    return AppTest.from_file(APP, default_timeout=20).run()


def add(at, name, days=20):
    at.selectbox[0].select(name).run()
    at.date_input[0].set_value(date.today() + timedelta(days=days)).run()
    next(b for b in at.button if b.label == "הוספה למזווה").click().run()
    assert not at.exception


def titles(at):
    return [s.value for s in at.subheader]


def test_1_recommends():
    at = start()
    for n in ("ביצים", "עגבניות", "בצל", "שום", "פלפל"):
        add(at, n)
    assert "שקשוקה · 100/100" in titles(at)


def test_2_urgent_item_goes_up():
    at = start()
    for n in ("ביצים", "עגבניות", "בצל", "פסטה", "שום"):
        add(at, n)
    assert titles(at)[0] == "חביתת ירק · 100/100"
    add(at, "שום", 1)  # עדכון: השום עומד להתקלקל
    assert titles(at)[0] == "פסטה ברוטב עגבניות · 100/100"
    assert any("מציל מקלקול: שום" in x.value for x in at.success)


def test_3_expired_not_used():
    at = start()
    add(at, "עוף", -1)
    assert titles(at) == []
    assert any("פג תוקף" in m.value for m in at.markdown)


def test_4_vegetarian():
    at = start()
    for n in ("עוף", "אורז", "גזר", "בצל"):
        add(at, n)
    assert any("עוף" in t for t in titles(at))
    at.checkbox[0].check().run()
    assert titles(at) and not any("עוף" in t for t in titles(at))


def test_5_remove():
    at = start()
    add(at, "ביצים")
    next(b for b in at.button if b.label == "הסרה").click().run()
    assert any("המזווה ריק" in i.value for i in at.info)


def test_6_difficulty_and_shopping_list():
    at = start()
    for n in ("ביצים", "עגבניות", "שום"):
        add(at, n)
    assert any("רשימת קניות" in h.value for h in at.header)
    assert any("בצל" in x.label for x in at.checkbox)
    at.radio[0].set_value("קל").run()
    assert not at.exception and "חביתת ירק · 67/100" in titles(at)
    assert not any("שקשוקה" in t for t in titles(at))
