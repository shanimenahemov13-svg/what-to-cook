"""
CONTROLLER - הלוגיקה של האפליקציה.  (גרסה ראשונה שנכתבה בעזרת AI - Claude)

מקבל את הנתונים מה-Model ואת הפעולות מה-View, ומחזיר תוצאות.
אין כאן שום קוד של מסכים, ולכן אפשר לבדוק כל פונקציה לבד.
"""
from datetime import date, timedelta

SOON_DAYS = 4          # "עומד להתקלקל" = נשארו עד 4 ימים
MATCH_WEIGHT = 0.7     # כמה חשוב שיש לי את המצרכים
RESCUE_WEIGHT = 0.3    # כמה חשוב להציל מצרכים שעומדים להתקלקל


# ---------- פעולות על המזווה ----------

def suggest_expiry(shelf_life_days, today=None):
    """תאריך התחלתי להצעה בטופס, לפי חיי המדף המשוערים של המצרך."""
    return (today or date.today()) + timedelta(days=int(shelf_life_days))


def add_item(pantry, name, expiry):
    """מוסיף מצרך. אם הוא כבר קיים - התאריך מתעדכן."""
    pantry[name] = expiry


def remove_item(pantry, name):
    pantry.pop(name, None)


def item_status(expiry, today=None):
    days_left = (expiry - (today or date.today())).days
    if days_left < 0:
        return "פג תוקף"
    if days_left <= SOON_DAYS:
        return "להשתמש בקרוב"
    return "תקין"


def split_pantry(pantry, today=None):
    """מחזיר שתי קבוצות: מה שמותר לבשל איתו, ומתוכו מה שדחוף."""
    usable, soon = set(), set()
    for name, expiry in pantry.items():
        status = item_status(expiry, today)
        if status == "פג תוקף":
            continue
        usable.add(name)
        if status == "להשתמש בקרוב":
            soon.add(name)
    return usable, soon


# ---------- הלוגיקה המרכזית: ציון ודירוג ----------

def score_recipe(needed, usable, soon):
    """
    ציון 0-100 למתכון אחד.
    match  = איזה חלק מהמצרכים של המתכון יש לי
    rescue = איזה חלק מהמצרכים הדחופים שלי המתכון מנצל
    """
    match = len(needed & usable) / len(needed)
    if not soon:                       # אין מה להציל - רק ההתאמה קובעת
        return round(100 * match)
    rescue = len(needed & soon) / len(soon)
    return round(100 * (MATCH_WEIGHT * match + RESCUE_WEIGHT * rescue))


def recommend(pantry, recipes, links, max_minutes=120, vegetarian_only=False,
              max_missing=2, today=None, difficulty=None):
    """מסנן את המתכונים, נותן ציון לכל אחד ומחזיר רשימה ממוינת."""
    usable, soon = split_pantry(pantry, today)
    needed_by_recipe = links.groupby("recipe_id")["ingredient"].apply(set)

    results = []
    for recipe in recipes.to_dict("records"):
        needed = needed_by_recipe[recipe["recipe_id"]]
        have = needed & usable
        missing = needed - usable

        if not have or len(missing) > max_missing:
            continue
        if recipe["minutes"] > max_minutes:
            continue
        if vegetarian_only and not recipe["vegetarian"]:
            continue
        if difficulty and recipe["difficulty"] != difficulty:
            continue

        results.append({
            **recipe,
            "score": score_recipe(needed, usable, soon),
            "have": sorted(have),
            "missing": sorted(missing),
            "rescued": sorted(needed & soon),
        })

    # ציון גבוה קודם; בשוויון - פחות חוסרים, אחר כך מי שמנצל יותר מצרכים, ואז המהיר
    results.sort(key=lambda r: (-r["score"], len(r["missing"]),
                                -len(r["have"]), r["minutes"]))
    return results


def shopping_list(results):
    """
    מאחד את המצרכים החסרים מכל המתכונים המוצגים לרשימה אחת.
    מצרך שחסר ליותר מתכונים מופיע קודם, כי הוא פותח יותר אפשרויות.
    """
    needed_for = {}
    for recipe in results:
        for item in recipe["missing"]:
            needed_for.setdefault(item, []).append(recipe["name"])
    return sorted(needed_for.items(), key=lambda pair: (-len(pair[1]), pair[0]))


def build_rating(recipe, rating):
    """מכין שורה אחת לטבלת הדירוגים. הציון וההצלה נלקחים מהתוצאה, לא מהמשתמש."""
    if rating not in (1, 2, 3, 4, 5):
        raise ValueError("הדירוג חייב להיות בין 1 ל-5")
    return {"recipe": recipe["name"], "score": recipe["score"], "rating": rating,
            "rescued": "כן" if recipe["rescued"] else "לא"}
