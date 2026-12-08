
import streamlit as st
import pandas as pd
import plotly.express as px

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

st.set_page_config(
    page_title="FoodieMap - Owner Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Restaurant Owner Dashboard")

st.write(
    "Understand restaurant performance through customer "
    "reviews, sentiment analysis and social media activity."
)

# Load datasets
restaurants = pd.read_csv("restaurants.csv")
reviews = pd.read_csv("reviews.csv")
social = pd.read_csv("social_media.csv")

# Sentiment analysis
analyzer = SentimentIntensityAnalyzer()

def analyse_sentiment(text):
    score = analyzer.polarity_scores(str(text))["compound"]

    if score >= 0.05:
        return "Positive"
    elif score <= -0.05:
        return "Negative"
    return "Neutral"

reviews["sentiment"] = reviews["review_text"].apply(
    analyse_sentiment
)

# Restaurant selection
restaurant = st.selectbox(
    "Select Restaurant",
    sorted(restaurants["name"].unique())
)

# Match selected restaurant with reviews
review_names = reviews["restaurant_name"].fillna("").str.strip()

# Handle the different Arabian Tea House names in the demo data
review_aliases = {
    "Arabian Tea House": "Arabian Tea House Restaurant & Cafe"
}

matching_name = next(
    (
        name for name, alias in review_aliases.items()
        if alias == restaurant
    ),
    restaurant
)

filtered_reviews = reviews[
    review_names == matching_name
]

filtered_social = social[
    social["restaurant_name"].fillna("").str.strip()
    == restaurant
]

restaurant_info = restaurants[
    restaurants["name"] == restaurant
].iloc[0]

# Calculate metrics
total_reviews = len(filtered_reviews)

positive = (
    filtered_reviews["sentiment"] == "Positive"
).sum()

negative = (
    filtered_reviews["sentiment"] == "Negative"
).sum()

neutral = (
    filtered_reviews["sentiment"] == "Neutral"
).sum()

total_posts = len(filtered_social)

st.subheader("Restaurant Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Restaurant Rating",
    f'⭐ {restaurant_info["rating"]}/5'
)

col2.metric("Total Reviews", total_reviews)

col3.metric("Positive Reviews", positive)

col4.metric("Social Media Posts", total_posts)

# Sentiment chart
st.subheader("Customer Sentiment Analysis")

if total_reviews > 0:

    sentiment_data = pd.DataFrame({
        "Sentiment": ["Positive", "Negative", "Neutral"],
        "Count": [positive, negative, neutral]
    })

    fig = px.pie(
        sentiment_data,
        names="Sentiment",
        values="Count",
        hole=0.4,
        title="Customer Feedback Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("No customer reviews are available for this restaurant.")

# Customer reviews
st.subheader("Customer Reviews")

if total_reviews > 0:
    st.dataframe(
        filtered_reviews[
            ["review_text", "sentiment"]
        ],
        use_container_width=True
    )

# Aspect analysis
st.subheader("Customer Feedback by Aspect")

aspects = {
    "Food": ["food", "taste", "pizza", "coffee", "dessert"],
    "Service": ["service", "staff", "waiting", "friendly"],
    "Ambience": ["ambience", "atmosphere", "interiors"],
    "Price": ["price", "expensive", "overpriced", "cost"]
}

aspect_counts = {}

all_reviews = " ".join(
    filtered_reviews["review_text"].fillna("").astype(str)
).lower()

for aspect, keywords in aspects.items():
    aspect_counts[aspect] = sum(
        all_reviews.count(word) for word in keywords
    )

aspect_data = pd.DataFrame({
    "Aspect": list(aspect_counts.keys()),
    "Mentions": list(aspect_counts.values())
})

fig2 = px.bar(
    aspect_data,
    x="Aspect",
    y="Mentions",
    title="Customer Discussion by Aspect"
)

st.plotly_chart(fig2, use_container_width=True)

# Social media activity
st.subheader("Social Media Activity")

if total_posts > 0:
    st.dataframe(
        filtered_social[
            ["platform", "creator", "title"]
        ],
        use_container_width=True
    )
else:
    st.info("No social media posts available.")

# Improvement suggestions
st.subheader("Business Improvement Suggestions")

if total_reviews > 0:

    if negative > positive:
        st.warning(
            "Negative feedback is high. Review customer complaints "
            "and identify areas that need improvement."
        )

    if aspect_counts["Service"] > 0:
        st.info(
            "Monitor service-related feedback and focus on "
            "improving customer experience."
        )

    if aspect_counts["Price"] > 0:
        st.info(
            "Customers have mentioned pricing. Review whether "
            "prices offer good value for money."
        )

    if positive > negative:
        st.success(
            "Customer feedback is generally positive. "
            "Continue maintaining service and food quality."
        )

else:
    st.info("Add customer reviews to generate improvement suggestions.")

st.caption(
    "Note: This prototype uses sample review and restaurant data. "
    "Aspect analysis counts keyword mentions, not positive or negative "
    "opinions about each aspect."
)
