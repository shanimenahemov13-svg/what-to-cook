"""
MODEL - שכבת הנתונים.  (גרסה ראשונה שנכתבה בעזרת AI - Claude)

טוען את שלוש הטבלאות שהמחברת ייצאה, ומגדיר איך נראה "המזווה" של המשתמש.
אין כאן חישובי ציון ואין כאן מסכים.
"""
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent / "data"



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
