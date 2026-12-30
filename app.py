"""
VIEW - המסכים.  (גרסה ראשונה שנכתבה בעזרת AI - Claude)

מציג נתונים וקולט פעולות. כל חישוב נעשה ב-controller.py.
הרצה:  streamlit run app.py
"""
import base64
from pathlib import Path

import streamlit as st

import controller
import model

st.set_page_config(page_title="מה מבשלים?", page_icon="🍅")

# ---------- עיצוב: צבעים, גופן וכיוון מימין לשמאל ----------
st.markdown(
    """<style>
    @import url('https://fonts.googleapis.com/css2?family=Heebo:wght@400;500;700;900&display=swap');
    :root {--red:#C4161C; --ink:#141414; --soft:#5C5C5C; --line:#D9D9D9; --page:#FFFFFF;}
    .stApp {background: var(--page); color: var(--ink); direction: rtl; color-scheme: light;}
    .stApp h1, .stApp h2, .stApp p, .stApp label, .stApp button, .stApp input,
    .stApp summary, .stApp .card, .stApp .item {font-family: 'Heebo', Arial, sans-serif;}
    .stApp h1, .stApp h2, .stApp p, .stApp label {color: var(--ink); text-align: right;}
    header[data-testid="stHeader"] {background: transparent;}
    .block-container {max-width: 980px; padding-top: 3.5rem;}

    .hero {display: grid; grid-template-columns: 1.1fr 1fr; background: #F4F1EC; border-radius: 28px;
           overflow: hidden; min-height: 340px;}
    .hero .words {padding: 44px 40px; align-self: center;}
    .hero .pic {font-size: 5rem;}
    .stApp .hero h1 {font-size: clamp(2.5rem, 6vw, 4rem); font-weight: 900; line-height: 1.02;
                     letter-spacing: -.02em; padding: 0; margin: 0;}
    .stApp .hero p {font-size: 1.15rem; margin: 16px 0 0;}
    @media (max-width: 640px) {
        .hero {grid-template-columns: 1fr;}
        .hero .pic {min-height: 200px; order: -1;}
        .hero .words {padding: 26px 24px 30px;}
    }
    .stApp h2 {font-size: 1.9rem; font-weight: 900; padding-top: 2.6rem;}
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {color: var(--soft); opacity: 1;}

    [data-testid="stSelectbox"] div, [data-testid="stSelectbox"] input, [data-testid="stSelectbox"] button,
    [data-testid="stDateInput"] div, [data-testid="stDateInput"] input, [data-testid="stDateInput"] button
        {background-color: #fff; color: var(--ink); border-radius: 12px;}
    [data-testid="stDateInput"] [role="group"] {direction: ltr;}
    [data-testid="stDateInput"] [role="spinbutton"] {color: var(--ink);}
    [data-testid="stSelectbox"] label div, [data-testid="stDateInput"] label div {background-color: transparent;}
    [data-testid="stRadio"] label:not(:has(input:checked)) > div > div:first-child,
    [data-testid="stRadio"] label:not(:has(input:checked)) > div > div:first-child > div,
    [data-testid="stCheckbox"] label:not(:has(input:checked)) > div:first-of-type
        {background: #fff; border-color: #8A8A8A;}
    [data-testid="stRadio"] label:has(input:checked) > div > div:first-child,
    [data-testid="stCheckbox"] label:has(input:checked) > div:first-of-type
        {background-color: var(--red); border-color: var(--red);}

    .stApp button[kind^="primary"] {background: var(--ink); border: none; border-radius: 99px; min-height: 50px;}
    .stApp button[kind^="primary"]:hover {background: var(--red);}
    .stApp button[kind^="primary"] p {color: #fff; font-weight: 700;}
    .stApp button[kind="secondary"] {background: transparent; border: none; border-radius: 0;}
    .stApp button[kind="secondary"] p {text-decoration: underline; text-underline-offset: 4px;}
    .stApp button[kind="secondary"]:hover p {color: var(--red);}
    .stApp button p {text-align: center;}

    [data-testid="stHorizontalBlock"] {flex-wrap: nowrap; gap: 8px; border-bottom: 1px solid var(--line);}
    [data-testid="stColumn"] {min-width: 0;}
    [data-testid="stColumn"]:last-child {min-width: 76px;}
    .item, .card {text-align: right; direction: rtl;}
    .item {padding: 8px 0;}
    .item b {margin-left: 10px; font-size: 1.05rem;}
    .item small {color: var(--soft); font-size: .9rem;}
    .tag {float: left; font-size: .9rem; font-weight: 700;}
    .ok {color: #1E6B3C;}
    .soon {color: #9A5200;}
    .bad {color: var(--red);}

    .grid {display: grid; grid-template-columns: repeat(auto-fill, minmax(270px, 1fr)); gap: 26px; margin-top: 18px; align-items: start;}
    .card {border-radius: 22px; overflow: hidden; background: #fff; border: 1px solid #E8E4DE;}
    .pic {position: relative; min-height: 210px; background-size: cover; background-position: center;
          display: flex; align-items: center; justify-content: center; gap: 6px; font-size: 3.6rem;}
    .score {position: absolute; top: 14px; left: 14px; background: #fff; color: var(--ink); border-radius: 99px;
            padding: 5px 14px; font-size: 1rem; font-weight: 900; direction: ltr;}
    .body {padding: 18px 20px 20px;}
    .name {display: block; font-size: 1.4rem; font-weight: 900; line-height: 1.2;}
    .meta {color: var(--soft); margin: 4px 0 12px;}
    .line {margin: 0 0 4px;}
    .line b {margin-left: 6px;}
    .save {background: var(--red); color: #fff; display: inline-block; border-radius: 99px; padding: 4px 14px; margin-top: 8px; font-weight: 700;}
    .card details {margin-top: 14px; border-top: 1px solid var(--line); padding-top: 12px;}
    .card summary {cursor: pointer; font-weight: 700;}
    .card summary:hover {color: var(--red);}
    .card details > b {display: block; margin-top: 14px;}
    .card ul, .card ol {margin: 6px 0 0; padding: 0 20px 0 0;}
    .card li {margin: 0 0 6px; padding: 0; font-family: 'Heebo', Arial, sans-serif;}
    </style>""",
    unsafe_allow_html=True,
)

ingredients = model.load_ingredients()
recipes = model.load_recipes()
links = model.load_recipe_ingredients()

if "pantry" not in st.session_state:
    st.session_state.pantry = model.new_pantry()
pantry = st.session_state.pantry


def html(text):
    st.markdown(text, unsafe_allow_html=True)


# ---------- תמונות ----------
# תמונה מהתיקייה images לפי סוג המנה. אם אין קובץ מתאים - מציגים איור של המצרכים.
IMAGES = Path(__file__).parent / "images"
EMOJI = {
    "עגבניות": "🍅", "רסק עגבניות": "🍅", "בצל": "🧅", "שום": "🧄", "פלפל": "🫑", "מלפפון": "🥒",
    "גזר": "🥕", "קישוא": "🥒", "תפוחי אדמה": "🥔", "בטטה": "🍠", "פטריות": "🍄", "לימון": "🍋",
    "אפונה": "🫛", "חציל": "🍆", "כרוב": "🥬", "ברוקולי": "🥦", "תרד": "🌿", "תירס": "🌽",
    "ביצים": "🥚", "חלב": "🥛", "שמנת": "🥛", "יוגורט": "🥛", "קוטג'": "🥛", "חמאה": "🧈",
    "גבינה צהובה": "🧀", "גבינה בולגרית": "🧀", "עוף": "🍗", "בשר טחון": "🥩", "סלמון": "🐟",
    "טונה": "🐟", "פסטה": "🍝", "אורז": "🍚", "קוסקוס": "🍚", "לחם": "🍞", "קמח": "🌾",
    "שיבולת שועל": "🌾", "עדשים": "🫘", "גרגירי חומוס": "🫘", "שעועית לבנה": "🫘",
    "קרם קוקוס": "🥥", "תפוח": "🍎", "בננה": "🍌",
}
COLORS = {"eggs": "#FFE7A8", "pasta": "#FFD3BF", "salad": "#D5EBC8", "soup": "#FFDDB0",
          "chicken": "#F9DDB8", "meat": "#F3C9C2", "fish": "#C9E3EE", "rice": "#EFE6D2",
          "bread": "#F2DCC0", "sweet": "#F8D5DF", "veg": "#DDE8C6", "noa": "#FFC9B5"}


def picture_type(recipe):
    """מחליט איזו תמונה מתאימה למתכון, לפי השם והמצרכים."""
    name, items = recipe["name"], set(recipe["have"] + recipe["missing"])
    if "של נועה" in name:
        return "noa"
    if any(w in name for w in ("פנקייק", "פרנץ", "עוגיות", "דייס", "שייק", "קרפים", "אפויים", "יוגורט")):
        return "sweet"
    for word, kind in (("מרק", "soup"), ("סלט", "salad"), ("פסטה", "pasta"), ("לחם", "bread"), ("טוסט", "bread")):
        if word in name:
            return kind
    for item, kind in (("עוף", "chicken"), ("בשר טחון", "meat"), ("סלמון", "fish"), ("טונה", "fish"),
                       ("אורז", "rice"), ("קוסקוס", "rice"), ("לחם", "bread"), ("ביצים", "eggs")):
        if item in items:
            return kind
    return "veg"


@st.cache_data
def load_picture(kind):
    for path in sorted(IMAGES.glob(f"{kind}.*")):
        suffix = path.suffix.lower().strip(".").replace("jpg", "jpeg")
        if suffix in ("jpeg", "png", "webp"):
            return f"data:image/{suffix};base64,{base64.b64encode(path.read_bytes()).decode()}"
    return None


def picture(kind, items, extra=""):
    photo = load_picture(kind)
    if photo:
        return f'<div class="pic" style="background-image:url({photo})">{extra}</div>'
    icons = list(dict.fromkeys(EMOJI[x] for x in items if x in EMOJI))[:3] or ["🍽️"]
    return (f'<div class="pic" style="background:{COLORS.get(kind, "#F4D9C6")}">'
            + "".join(f"<span>{icon}</span>" for icon in icons) + f"{extra}</div>")


html('<div class="hero"><div class="words"><h1>מה מבשלים ממה שיש?</h1>'
     '<p>מה נשאר לך במקרר? בואו נבשל מזה משהו טעים לפני שמתקלקל</p></div>'
     + picture("hero", ["עגבניות", "ביצים", "חציל"]) + '</div>')
st.caption("הגרסה הראשונה של האפליקציה נבנתה בעזרת AI (Claude).")

# ---------- מסך 1: המזווה שלי ----------
st.header("1. מה יש לי בבית")

shelf_life = dict(zip(ingredients["name"], ingredients["shelf_life_days"]))
choice = st.selectbox("מצרך", sorted(shelf_life), index=None,
                      placeholder="בחרו מצרך או הקלידו את שמו")
if choice:
    expiry = st.date_input("תאריך תפוגה",
                           value=controller.suggest_expiry(shelf_life[choice]),
                           format="DD/MM/YYYY", key=f"exp_{choice}")
    st.caption("התאריך הוא הערכה בלבד. עדכנו אותו לפי מה שכתוב על האריזה.")
    st.caption("המצרך כבר במזווה? הוסיפו אותו שוב כדי לעדכן את התאריך.")
    if st.button("הוספה למזווה", type="primary", width="stretch"):
        controller.add_item(pantry, choice, expiry)
        st.rerun()

if not pantry:
    html('<div class="item">המזווה ריק. הוסיפו מצרך אחד לפחות כדי לקבל המלצות.</div>')

STYLE = {"תקין": "ok", "להשתמש בקרוב": "soon", "פג תוקף": "bad"}
for name, expiry in sorted(pantry.items(), key=lambda item: item[1]):
    status = controller.item_status(expiry)
    row, button = st.columns([5, 1], vertical_alignment="center")
    with row:
        html(f'<div class="item"><span class="tag {STYLE[status]}">{status}</span>'
             f'<b>{name}</b><small>עד {expiry:%d/%m/%Y}</small></div>')
    if button.button("הסרה", key=f"del_{name}", width="stretch"):
        controller.remove_item(pantry, name)
        st.rerun()

# ---------- מסך 2: סינון והמלצות ----------
st.header("2. מה אפשר לבשל")

TIMES = {"עד 15 דקות": 15, "עד חצי שעה": 30, " עד ארבעים וחמש דקות" : 45,  "עד שעה": 60, "הכול": 120}
time_choice = st.radio("זמן הכנה", list(TIMES), index=3 , horizontal=True)
MISSING = {"כלום": 0, "מצרך אחד": 1, "עד 2": 2, "עד 4": 4}
missing_choice = st.radio("כמה מצרכים מותר שיחסרו", list(MISSING), index=2, horizontal=True)
difficulty = st.radio("רמת קושי", ["הכול", "קל", "בינוני", "מאתגר"], horizontal=True)
vegetarian_only = st.checkbox("רק צמחוני")

results = controller.recommend(pantry, recipes, links, TIMES[time_choice],
                               vegetarian_only, MISSING[missing_choice],
                               difficulty=None if difficulty == "הכול" else difficulty)
shown = results[:6]

if pantry and not results:
    st.warning("לא נמצא מתכון מתאים. נסו להוסיף מצרכים או להקל בסינון.")



def full_recipe(recipe):
    """בונה רשימת כמויות ושלבים ממוספרים מתוך הטקסט שבטבלה."""
    amounts = "".join(f"<li>{x}</li>" for x in recipe["quantities"].split(", "))
    steps = "".join(f"<li>{x}</li>" for x in recipe["steps"].split(" / "))
    return f"<b>מצרכים ל-2 מנות בערך</b><ul>{amounts}</ul><b>הכנה</b><ol>{steps}</ol>"


cards = ""
for r in shown:
    missing = (f'<div class="line"><b>חסר</b>{", ".join(r["missing"])}</div>'
               if r["missing"] else "")
    rescued = (f'<div class="save">מציל מקלקול: {", ".join(r["rescued"])}</div>'
               if r["rescued"] else "")
    score = f'<span class="score">{r["score"]}/100</span>'
    cards += (
        '<div class="card">' + picture(picture_type(r), r["have"] + r["missing"], score)
        + f'<div class="body"><span class="name">{r["name"]}</span>'
        f'<div class="meta">{r["minutes"]} דקות · {r["difficulty"]}</div>'
        f'<div class="line"><b>יש לי</b>{", ".join(r["have"])}</div>{missing}{rescued}'
        f'<details><summary>למתכון המלא</summary>{full_recipe(r)}</details></div></div>')
if cards:
    st.caption("הציון: כמה מהמצרכים יש לכם. כשמשהו עומד להתקלקל, 30 מהנקודות הן על ניצול שלו.")
    html(f'<div class="grid">{cards}</div>')
    st.caption("הכמויות והשלבים נכתבו בעזרת AI ולא נוסו במטבח, חוץ מ\"שקשוקה של נועה\". טעמו והתאימו, "
               "וודאו שביצים, עוף, בשר ודגים מבושלים היטב.")

# ---------- מסך 3: דירוג ----------
rated = st.session_state.setdefault("rated", [])
if st.session_state.pop("thanks", False):
    st.success("תודה! הדירוג נשמר.")
to_rate = {r["name"]: r for r in shown if r["name"] not in rated}
if to_rate:
    st.header("3. מה דעתכם?")
    with st.form("rating"):
        name = st.selectbox("איזה מתכון לדרג", list(to_rate))
        rating = st.radio("כמה ההמלצה מתאימה לכם? (1 = בכלל לא, 5 = מאוד)", [1, 2, 3, 4, 5],
                          index=None, horizontal=True)
        st.caption("הדירוג אנונימי. נשמרים רק שם המתכון, הציון שלו, הדירוג והאם הוא מציל מצרך.")
        sent = st.form_submit_button("שליחת הדירוג", type="primary", width="stretch")
    if sent and rating is None:
        st.warning("בחרו דירוג בין 1 ל-5.")
    elif sent and model.save_rating(controller.build_rating(to_rate[name], rating)):
        rated.append(name)
        st.session_state["thanks"] = True
        st.rerun()
    elif sent:
        st.error("הדירוג לא נשמר. בדקו את החיבור ונסו שוב.")

# ---------- מסך 4: רשימת קניות ----------
to_buy = controller.shopping_list(shown)
if to_buy:
    st.header("4. רשימת קניות")
    st.caption("מה שחסר למתכונים שמוצגים למעלה. קודם מה שמתאים להכי הרבה מתכונים.")
    for item, names in to_buy:
        st.checkbox(f"**{item}** · בשביל: {', '.join(names)}", key=f"buy_{item}")
