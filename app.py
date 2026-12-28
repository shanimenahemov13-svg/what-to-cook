"""
VIEW - המסכים.  (גרסה ראשונה שנכתבה בעזרת AI - Claude)

מציג נתונים וקולט פעולות. כל חישוב נעשה ב-controller.py.
הרצה:  streamlit run app.py
"""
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
    .block-container {max-width: 780px; padding-top: 3.5rem;}

    .hero {border-top: 6px solid var(--red); border-bottom: 1px solid var(--ink); padding: 26px 0 30px;}
    .stApp .hero h1 {font-size: clamp(2.6rem, 9vw, 4.4rem); font-weight: 900; line-height: 1;
                     letter-spacing: -.02em; padding: 0; margin: 0;}
    .stApp .hero p {font-size: 1.15rem; margin: 16px 0 0; max-width: 30em;}
    .stApp h2 {font-size: 1.9rem; font-weight: 900; padding-top: 2.6rem;}
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {color: var(--soft); opacity: 1;}

    [data-testid="stSelectbox"] div, [data-testid="stSelectbox"] input, [data-testid="stSelectbox"] button,
    [data-testid="stDateInput"] div, [data-testid="stDateInput"] input, [data-testid="stDateInput"] button
        {background-color: #fff; color: var(--ink); border-radius: 0;}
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

    .stApp button[kind="primary"] {background: var(--ink); border: none; border-radius: 0; min-height: 48px;}
    .stApp button[kind="primary"]:hover {background: var(--red);}
    .stApp button[kind="primary"] p {color: #fff; font-weight: 700;}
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

    .card {border-top: 2px solid var(--ink); padding: 18px 0 4px; margin-top: 14px;}
    .top {display: flex; justify-content: space-between; align-items: flex-start; gap: 16px;}
    .name {font-size: 1.7rem; font-weight: 900; line-height: 1.15;}
    .score {color: var(--red); font-size: 1.7rem; font-weight: 900; line-height: 1.15;
            direction: ltr; white-space: nowrap;}
    .meta {color: var(--soft); margin: 4px 0 12px;}
    .line {margin: 0 0 4px;}
    .line b {margin-left: 6px;}
    .save {background: var(--red); color: #fff; display: inline-block; padding: 4px 12px; margin-top: 8px; font-weight: 700;}
    [data-testid="stExpander"] details {background: #fff; border: none; border-radius: 0;}
    [data-testid="stExpander"] summary {background: #fff; color: var(--ink); padding-right: 0;}
    [data-testid="stExpander"] summary:hover {color: var(--red);}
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


html('<div class="hero"><h1>מה מבשלים ממה שיש?</h1>'
     '<p>מוסיפים מה שיש במקרר, ומקבלים מתכונים לפני שהאוכל מתקלקל</p></div>')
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

TIMES = {"עד 15 דקות": 15, "עד חצי שעה": 30, "עד שעה": 60, "הכול": 120}
time_choice = st.radio("זמן הכנה", list(TIMES), index=2, horizontal=True)
MISSING = {"כלום": 0, "מצרך אחד": 1, "עד 2": 2, "עד 4": 4}
missing_choice = st.radio("כמה מצרכים מותר שיחסרו", list(MISSING), index=2, horizontal=True)
difficulty = st.radio("רמת קושי", ["הכול", "קל", "בינוני", "מאתגר"], horizontal=True)
vegetarian_only = st.checkbox("רק צמחוני")

results = controller.recommend(pantry, recipes, links, TIMES[time_choice],
                               vegetarian_only, MISSING[missing_choice],
                               difficulty=None if difficulty == "הכול" else difficulty)
shown = results[:5]

if pantry and not results:
    st.warning("לא נמצא מתכון מתאים. נסו להוסיף מצרכים או להקל בסינון.")

for r in shown:
    have = f'<div class="line"><b>יש לי</b>{", ".join(r["have"])}</div>'
    missing = (f'<div class="line"><b>חסר</b>{", ".join(r["missing"])}</div>'
               if r["missing"] else "")
    rescued = (f'<div class="save">מציל מקלקול: {", ".join(r["rescued"])}</div>'
               if r["rescued"] else "")
    html(f'<div class="card"><div class="top"><span class="name">{r["name"]}</span>'
         f'<span class="score">{r["score"]}/100</span></div>'
         f'<div class="meta">{r["minutes"]} דקות · {r["difficulty"]}</div>'
         f'{have}{missing}{rescued}</div>')
    with st.expander("אופן ההכנה"):
        st.write(r["instructions"])

# ---------- מסך 3: רשימת קניות ----------
to_buy = controller.shopping_list(shown)
if to_buy:
    st.header("3. רשימת קניות")
    st.caption("מה שחסר למתכונים שמוצגים למעלה. קודם מה שמתאים להכי הרבה מתכונים.")
    for item, names in to_buy:
        st.checkbox(f"**{item}** · בשביל: {', '.join(names)}", key=f"buy_{item}")
