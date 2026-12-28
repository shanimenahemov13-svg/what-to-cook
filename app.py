"""
VIEW - המסכים.  (גרסה ראשונה שנכתבה בעזרת AI - Claude)

מציג נתונים וקולט פעולות. כל חישוב נעשה ב-controller.py.
הרצה:  streamlit run app.py
"""
import streamlit as st

import controller
import model

st.set_page_config(page_title="מה מבשלים?", page_icon="🍲")
st.markdown(
    """<style>
    .stApp, section[data-testid="stSidebar"] {direction: rtl; text-align: right;}
    .stApp h1, .stApp h2, .stApp h3, .stApp p {direction: rtl; text-align: right; width: 100%;}
    .stApp button p {text-align: center;}
    div[data-testid="stSlider"] div[role="slider"] p {width: auto;}
    div[data-testid="stSlider"] {direction: ltr;}
    </style>""",
    unsafe_allow_html=True,
)

ingredients = model.load_ingredients()
recipes = model.load_recipes()
links = model.load_recipe_ingredients()

if "pantry" not in st.session_state:
    st.session_state.pantry = model.new_pantry()
pantry = st.session_state.pantry

st.title("מה מבשלים ממה שיש?")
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
    if st.button("הוספה למזווה", type="primary"):
        controller.add_item(pantry, choice, expiry)
        st.rerun()

if not pantry:
    st.info("המזווה ריק. הוסיפו מצרך אחד לפחות כדי לקבל המלצות.")

ICONS = {"תקין": "🟢", "להשתמש בקרוב": "🟠", "פג תוקף": "🔴"}
for name, expiry in sorted(pantry.items(), key=lambda item: item[1]):
    status = controller.item_status(expiry)
    text, button = st.columns([4, 1])
    text.write(f"{ICONS[status]} **{name}** · {expiry:%d/%m/%Y} · {status}")
    if button.button("הסרה", key=f"del_{name}"):
        controller.remove_item(pantry, name)
        st.rerun()

# ---------- מסך 2: סינון והמלצות ----------
st.header("2. מה אפשר לבשל")

max_minutes = st.slider("זמן הכנה מרבי (דקות)", 10, 120, 60, step=5)
max_missing = st.slider("כמה מצרכים מותר שיחסרו", 0, 4, 2)
difficulty = st.radio("רמת קושי", ["הכול", "קל", "בינוני", "מאתגר"], horizontal=True)
vegetarian_only = st.checkbox("רק צמחוני")

results = controller.recommend(pantry, recipes, links, max_minutes,
                               vegetarian_only, max_missing,
                               difficulty=None if difficulty == "הכול" else difficulty)
shown = results[:5]

if pantry and not results:
    st.warning("לא נמצא מתכון מתאים. נסו להוסיף מצרכים או להקל בסינון.")

for r in shown:
    with st.container(border=True):
        st.subheader(f"{r['name']} · {r['score']}/100")
        st.write(f"{r['minutes']} דקות · {r['difficulty']}")
        st.write("יש לי: " + ", ".join(r["have"]))
        if r["missing"]:
            st.write("חסר: " + ", ".join(r["missing"]))
        if r["rescued"]:
            st.success("מציל מקלקול: " + ", ".join(r["rescued"]))
        with st.expander("אופן ההכנה"):
            st.write(r["instructions"])

# ---------- מסך 3: רשימת קניות ----------
to_buy = controller.shopping_list(shown)
if to_buy:
    st.header("3. רשימת קניות")
    st.caption("מה שחסר למתכונים שמוצגים למעלה. קודם מה שמתאים להכי הרבה מתכונים.")
    for item, names in to_buy:
        st.checkbox(f"**{item}** · בשביל: {', '.join(names)}", key=f"buy_{item}")
