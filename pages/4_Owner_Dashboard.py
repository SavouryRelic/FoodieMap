
import streamlit as st
import pandas as pd
import plotly.express as px
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

st.set_page_config(
    page_title="FoodieMap | Owner Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
        color: #26382E !important;
    }

    .stApp {
        background: linear-gradient(135deg, #FFFAF5, #F2FAF3);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #E8F5EA, #FFF0E8);
    }

    .hero {
        background: linear-gradient(120deg, #FFE0D1, #FFF0E5, #DDF2E2);
        padding: 35px;
        border-radius: 22px;
        margin-bottom: 25px;
        border: 1px solid #F4D9CB;
    }

    .hero h1 {
        color: #244C3A !important;
        font-size: 35px;
        font-weight: 800;
    }

    .hero p {
        color: #52665A !important;
        font-size: 15px;
    }

    .section-heading {
        color: #E66C43 !important;
        font-size: 24px;
        font-weight: 800;
        margin-top: 18px;
    }

    h1, h2, h3, h4, p, span, label {
        color: #26382E;
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #E2EDE2;
        padding: 18px;
        border-radius: 16px;
        box-shadow: 0 4px 12px rgba(35, 76, 58, 0.05);
    }

    [data-testid="stMetricValue"] {
        color: #244C3A !important;
    }

    [data-testid="stMetricLabel"] {
        color: #52665A !important;
    }

    hr {
        border-color: #F1D7C9;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HERO ----------------

st.markdown("""
<div class="hero">
    <h1>📊 Restaurant Owner Dashboard</h1>
    <p>
        Your restaurant's performance at a glance.
        Explore customer sentiment, feedback patterns and
        social media activity to make better business decisions.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- LOAD DATA ----------------

restaurants = pd.read_csv("restaurants.csv")
reviews = pd.read_csv("reviews.csv")
social = pd.read_csv("social_media.csv")

reviews["restaurant_name"] = (
    reviews["restaurant_name"].fillna("").astype(str).str.strip()
)

reviews["review_text"] = (
    reviews["review_text"].fillna("").astype(str)
)

social["restaurant_name"] = (
    social["restaurant_name"].fillna("").astype(str).str.strip()
)


# ---------------- SENTIMENT ANALYSIS ----------------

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


# ---------------- RESTAURANT SELECTION ----------------

st.markdown(
    '<div class="section-heading">🔎 Select Restaurant</div>',
    unsafe_allow_html=True
)

restaurant = st.selectbox(
    "Choose a restaurant to view its performance",
    sorted(restaurants["name"].dropna().unique())
)

review_names = reviews["restaurant_name"]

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
    social["restaurant_name"] == restaurant
]

restaurant_info = restaurants[
    restaurants["name"] == restaurant
].iloc[0]


# ---------------- CALCULATE METRICS ----------------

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


# ---------------- PERFORMANCE OVERVIEW ----------------

st.divider()

st.markdown(
    '<div class="section-heading">📈 Restaurant Performance Overview</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "⭐ Restaurant Rating",
    f'{restaurant_info["rating"]}/5'
)

col2.metric(
    "📝 Total Reviews",
    total_reviews
)

col3.metric(
    "😊 Positive Reviews",
    positive
)

col4.metric(
    "📱 Social Media Posts",
    total_posts
)


# ---------------- SENTIMENT ANALYSIS ----------------

st.divider()

st.markdown(
    '<div class="section-heading">🧠 Customer Sentiment Analysis</div>',
    unsafe_allow_html=True
)

if total_reviews > 0:

    sentiment_data = pd.DataFrame({
        "Sentiment": ["Positive", "Negative", "Neutral"],
        "Count": [positive, negative, neutral]
    })

    fig = px.pie(
        sentiment_data,
        names="Sentiment",
        values="Count",
        hole=0.48,
        color="Sentiment",
        color_discrete_map={
            "Positive": "#80BFA0",
            "Negative": "#F0784E",
            "Neutral": "#F4C66A"
        }
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Poppins",
            color="#244C3A"
        ),
        legend_title_text="Customer Opinion"
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("No customer reviews are available for this restaurant.")


# ---------------- CUSTOMER REVIEWS ----------------

st.divider()

st.markdown(
    '<div class="section-heading">💬 Customer Reviews</div>',
    unsafe_allow_html=True
)

if total_reviews > 0:

    display_reviews = filtered_reviews[
        ["review_text", "sentiment"]
    ].copy()

    display_reviews.columns = [
        "Customer Review",
        "Sentiment"
    ]

    st.dataframe(
        display_reviews,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No customer reviews available yet.")


# ---------------- ASPECT ANALYSIS ----------------

st.divider()

st.markdown(
    '<div class="section-heading">🔍 Customer Feedback by Aspect</div>',
    unsafe_allow_html=True
)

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
    color="Aspect",
    color_discrete_sequence=[
        "#F0784E",
        "#80BFA0",
        "#F4C66A",
        "#77A9A0"
    ]
)

fig2.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(
        family="Poppins",
        color="#244C3A"
    ),
    showlegend=False,
    xaxis_title="Customer Feedback Category",
    yaxis_title="Keyword Mentions"
)

st.plotly_chart(fig2, use_container_width=True)


# ---------------- SOCIAL MEDIA ACTIVITY ----------------

st.divider()

st.markdown(
    '<div class="section-heading">📱 Social Media Activity</div>',
    unsafe_allow_html=True
)

if total_posts > 0:

    social_display = filtered_social[
        ["platform", "creator", "title"]
    ].copy()

    social_display.columns = [
        "Platform",
        "Creator",
        "Post Title"
    ]

    st.dataframe(
        social_display,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No social media posts available for this restaurant.")


# ---------------- BUSINESS SUGGESTIONS ----------------

st.divider()

st.markdown(
    '<div class="section-heading">💡 Business Improvement Suggestions</div>',
    unsafe_allow_html=True
)

if total_reviews > 0:

    suggestions = []

    if negative > positive:
        suggestions.append(
            "⚠️ Negative feedback is high. Review customer complaints "
            "and identify areas that need improvement."
        )

    if aspect_counts["Service"] > 0:
        suggestions.append(
            "👥 Customers mention service. Monitor service-related "
            "feedback and focus on improving customer experience."
        )

    if aspect_counts["Price"] > 0:
        suggestions.append(
            "💰 Customers mention pricing. Review whether prices "
            "offer good value for money."
        )

    if positive > negative:
        suggestions.append(
            "🌟 Customer feedback is generally positive. "
            "Continue maintaining food and service quality."
        )

    if not suggestions:
        suggestions.append(
            "📌 Continue monitoring customer feedback to identify "
            "areas where the restaurant can improve."
        )

    for suggestion in suggestions:
        st.info(suggestion)

else:
    st.info("Add customer reviews to generate improvement suggestions.")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "FoodieMap 🍊 | Turning Customer Opinions into Business Insights."
)

st.caption(
    "Note: This prototype uses sample restaurant and review data. "
    "Aspect analysis counts keyword mentions, not positive or negative "
    "opinions about each aspect. Social media entries are demonstration data."
)
