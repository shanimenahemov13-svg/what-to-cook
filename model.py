"""
MODEL - שכבת הנתונים.  (גרסה ראשונה שנכתבה בעזרת AI - Claude)

טוען את שלוש הטבלאות שהמחברת ייצאה, מגדיר איך נראה "המזווה" של המשתמש,
ושומר את הדירוגים של המשתמשים ב-Google Sheets.
אין כאן חישובי ציון ואין כאן מסכים.
"""
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

DATA_DIR = Path(__file__).parent / "data"

# הדירוגים נשלחים לטופס Google, והטופס שומר כל דירוג כשורה בגיליון
FORM_URL = ("https://docs.google.com/forms/d/e/"
            "1FAIpQLSd1651XJ_QcrQXvtbaye30YTMadM-uXP7wS9sAo09LO3NRSJQ/formResponse")
FORM_FIELDS = {"recipe": "entry.2064374757", "score": "entry.1159366324",
               "rating": "entry.1411866491", "rescued": "entry.245899868"}


def load_ingredients():
    return pd.read_csv(DATA_DIR / "ingredients.csv")


def load_recipes():
    return pd.read_csv(DATA_DIR / "recipes.csv")


def load_recipe_ingredients():
    """טבלת קשר: כל שורה אומרת 'מתכון X צריך מצרך Y'."""
    return pd.read_csv(DATA_DIR / "recipe_ingredients.csv")


def new_pantry():
    """המזווה הוא מילון: שם מצרך -> תאריך תפוגה."""
    return {}


def save_rating(row):
    """שומר דירוג אחד. מחזיר True אם השמירה הצליחה ו-False אם לא."""
    data = urlencode({FORM_FIELDS[name]: value for name, value in row.items()})
    try:
        with urlopen(FORM_URL, data.encode("utf-8"), timeout=10) as answer:
            return answer.status == 200
    except (URLError, TimeoutError):
        return False
