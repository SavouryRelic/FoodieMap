
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="FoodieMap",
    page_icon="🍽️",
    layout="wide"
)

st.title("🍽️ Welcome to FoodieMap")
st.subheader("Smart Restaurant Discovery")

st.write(
    "Discover restaurants based on your preferences "
    "and explore food experiences through social media."
)

restaurants = pd.read_csv("restaurants.csv")

text_columns = [
    "name", "cuisine", "ambience", "facilities", "area"
]

for col in text_columns:
    restaurants[col] = (
        restaurants[col].fillna("").astype(str).str.strip()
    )

st.sidebar.header("Your Preferences")

cuisine = st.sidebar.selectbox(
    "Preferred Cuisine",
    ["Any"] + sorted(restaurants["cuisine"].unique().tolist())
)

area = st.sidebar.selectbox(
    "Preferred Location",
    ["Any"] + sorted(restaurants["area"].unique().tolist())
)

ambience = st.sidebar.selectbox(
    "Preferred Ambience",
    ["Any"] + sorted(restaurants["ambience"].unique().tolist())
)

budget = st.sidebar.slider(
    "Maximum Budget (AED)",
    10, 200, 120
)

all_facilities = sorted({
    item.strip()
    for value in restaurants["facilities"]
    for item in value.split(";")
    if item.strip()
})

facility = st.sidebar.selectbox(
    "Required Facility",
    ["Any"] + all_facilities
)


def recommend_restaurants(
    data, cuisine, area, ambience, budget, facility
):

    results = data.copy()

    def calculate_score(row):

        score = 0

        # Cuisine: 25%

        if cuisine == "Any" or row["cuisine"].lower() == cuisine.lower():
            score += 25

        # Location: 15%

        if area == "Any" or row["area"].lower() == area.lower():
            score += 15

        # Ambience: 15%

        if ambience == "Any" or row["ambience"].lower() == ambience.lower():
            score += 15

        # Budget: 20%

        if row["price"] <= budget:
            score += 20
        else:
            penalty = ((row["price"] - budget) / budget) * 20
            score += max(0, 20 - penalty)

        # Facilities: 10%

        facilities = [
            item.strip().lower()
            for item in row["facilities"].split(";")
        ]

        if facility == "Any" or facility.lower() in facilities:
            score += 10

        # Rating: 15%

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

st.subheader("Your Recommended Restaurants")

for _, restaurant in recommendations.iterrows():

    with st.container(border=True):

        st.subheader(restaurant["name"])

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Recommendation Score",
            f'{restaurant["recommendation_score"]}%'
        )

        col2.metric("Rating", f'⭐ {restaurant["rating"]}')

        col3.metric(
            "Average Budget",
            f'AED {restaurant["price"]}'
        )

        st.write("Cuisine:", restaurant["cuisine"])
        st.write("Location:", restaurant["area"])
        st.write("Ambience:", restaurant["ambience"])
        st.write("Facilities:", restaurant["facilities"])

        if restaurant["price"] > budget:
            st.caption("This restaurant is above your selected budget.")
        else:
            st.caption("This restaurant is within your selected budget.")
