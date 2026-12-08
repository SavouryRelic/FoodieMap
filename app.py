
import streamlit as st
import pandas as pd
import html

st.set_page_config(
    page_title="FoodieMap",
    page_icon="🍊",
    layout="wide"
)

st.markdown("""
<style>

    .stApp {
        background: linear-gradient(135deg, #FFFAF5 0%, #F2FAF3 100%);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #E8F5EA, #FFF0E8);
    }

    .hero {
        background: linear-gradient(120deg, #FFE0D1, #FFF0E5, #DDF2E2);
        padding: 40px;
        border-radius: 24px;
        margin-bottom: 28px;
    }

    .hero h1 {
        color: #244C3A !important;
        font-size: 40px;
        font-weight: 800;
    }

    .hero p {
        color: #52665A !important;
    }

    .section-heading {
        color: #E66C43 !important;
        font-size: 26px;
        font-weight: 800;
    }

    .restaurant-card {
        background: linear-gradient(110deg, #FFFFFF, #FFF0E8);
        border: 1px solid #F4D9CB;
        border-left: 6px solid #F0784E;
        border-radius: 18px;
        padding: 24px;
        margin-bottom: 12px;
    }

    .restaurant-name {
        color: #244C3A !important;
        font-size: 22px;
        font-weight: 800;
    }

    .restaurant-info {
        color: #52665A !important;
        font-size: 14px;
        margin-top: 12px;
    }

    .score-pill {
        background: #FFE4D7;
        color: #C6532E !important;
        padding: 8px 14px;
        border-radius: 20px;
        font-weight: 700;
    }

    p, span, label {
        color: #26382E !important;
    }

    h1, h2, h3, h4 {
        color: #244C3A !important;
    }

    [data-testid="stMetric"] {
        background: #F0F8F0;
        border: 1px solid #D8E9D9;
        padding: 17px;
        border-radius: 16px;
    }

    [data-testid="stMetricValue"] {
        color: #244C3A !important;
    }

    [data-testid="stMetricLabel"] {
        color: #52665A !important;
    }

    .stButton > button {
        background-color: #F0784E;
        color: white !important;
        border-radius: 12px;
        border: none;
    }

    hr {
        border-color: #F1D7C9;
    }

</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------

restaurants = pd.read_csv("restaurants.csv")

text_columns = [
    "name", "cuisine", "ambience", "facilities", "area"
]

for col in text_columns:
    restaurants[col] = (
        restaurants[col].fillna("").astype(str).str.strip()
    )

restaurants["price"] = pd.to_numeric(
    restaurants["price"], errors="coerce"
).fillna(0)

restaurants["rating"] = pd.to_numeric(
    restaurants["rating"], errors="coerce"
).fillna(0)


# ---------------- HERO SECTION ----------------

st.markdown("""
<div class="hero">
    <h1>🍊 Find Your Next Favourite!</h1>
    <p>
        Explore Dubai's food scene, discover hidden gems
        and find restaurants that match your taste.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.markdown("## 🍽️ FoodieMap")
st.sidebar.caption("Your personal restaurant discovery guide")
st.sidebar.divider()

st.sidebar.markdown("### 🎯 Your Preferences")
st.sidebar.write("Tell us what you're in the mood for!")

cuisine = st.sidebar.selectbox(
    "🍴 Preferred Cuisine",
    ["Any"] + sorted(restaurants["cuisine"].unique().tolist())
)

area = st.sidebar.selectbox(
    "📍 Preferred Location",
    ["Any"] + sorted(restaurants["area"].unique().tolist())
)

ambience = st.sidebar.selectbox(
    "✨ Preferred Ambience",
    ["Any"] + sorted(restaurants["ambience"].unique().tolist())
)

budget = st.sidebar.slider(
    "💰 Maximum Budget (AED)", 10, 200, 120
)

all_facilities = sorted({
    item.strip()
    for value in restaurants["facilities"]
    for item in value.split(";")
    if item.strip()
})

facility = st.sidebar.selectbox(
    "🪑 Required Facility",
    ["Any"] + all_facilities
)

st.sidebar.divider()
st.sidebar.caption("Made with ❤️ for food lovers")


# ---------------- RECOMMENDATION ALGORITHM ----------------

def recommend_restaurants(
    data, cuisine, area, ambience, budget, facility
):
    results = data.copy()

    def calculate_score(row):
        score = 0

        if cuisine == "Any" or row["cuisine"].lower() == cuisine.lower():
            score += 25

        if area == "Any" or row["area"].lower() == area.lower():
            score += 15

        if ambience == "Any" or row["ambience"].lower() == ambience.lower():
            score += 15

        if row["price"] <= budget:
            score += 20
        else:
            penalty = ((row["price"] - budget) / budget) * 20
            score += max(0, 20 - penalty)

        facilities = [
            item.strip().lower()
            for item in row["facilities"].split(";")
        ]

        if facility == "Any" or facility.lower() in facilities:
            score += 10

        score += (float(row["rating"]) / 5) * 15

        return round(score, 2)

    results["recommendation_score"] = results.apply(
        calculate_score, axis=1
    )

    return results.sort_values(
        "recommendation_score", ascending=False
    )


recommendations = recommend_restaurants(
    restaurants, cuisine, area, ambience, budget, facility
)


# ---------------- QUICK OVERVIEW ----------------

st.markdown(
    '<div class="section-heading">Your Food Discovery</div>',
    unsafe_allow_html=True
)

st.caption("Here is a quick look at your restaurant options.")

col1, col2, col3 = st.columns(3)

col1.metric("🍴 Restaurants", len(recommendations))
col2.metric("⭐ Best Rating", f'{recommendations["rating"].max():.1f}/5')
col3.metric("💰 Your Budget", f"AED {budget}")

st.divider()


# ---------------- RESTAURANT RECOMMENDATIONS ----------------

st.markdown(
    '<div class="section-heading">✨ Recommended For You</div>',
    unsafe_allow_html=True
)

st.caption(
    "Restaurants are ranked according to how well they match your preferences."
)

if recommendations.empty:
    st.warning("No restaurants found. Try changing your preferences.")

else:
    for _, restaurant in recommendations.iterrows():

        name = html.escape(str(restaurant["name"]))
        cuisine_name = html.escape(str(restaurant["cuisine"]))
        location = html.escape(str(restaurant["area"]))
        ambience_name = html.escape(str(restaurant["ambience"]))
        facilities = html.escape(str(restaurant["facilities"]))

        score = restaurant["recommendation_score"]
        rating = restaurant["rating"]
        price = restaurant["price"]

        st.markdown(f"""
        <div class="restaurant-card">
            <div class="restaurant-name">🍽️ {name}</div>
            <span class="score-pill">
                ✨ {score}% Match
            </span>
            <div class="restaurant-info">
                📍 {location} &nbsp; | &nbsp;
                🍴 {cuisine_name} &nbsp; | &nbsp;
                ✨ {ambience_name}
            </div>
            <div class="restaurant-info">
                🪑 {facilities}
            </div>
        </div>
        """, unsafe_allow_html=True)

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric("Match Score", f"{score}%")
        metric2.metric("Customer Rating", f"⭐ {rating:.1f}/5")
        metric3.metric("Average Budget", f"AED {price:.0f}")

        if price > budget:
            st.caption("⚠️ This restaurant is above your selected budget.")
        else:
            st.caption("✅ This restaurant is within your selected budget.")

        st.progress(min(max(float(score) / 100, 0), 1))

        st.write("")


# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    "<center><p style='color:#829187;'>"
    "FoodieMap 🍊 | Discover. Explore. Enjoy."
    "</p></center>",
    unsafe_allow_html=True
)
