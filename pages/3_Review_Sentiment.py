
import streamlit as st
import pandas as pd
import plotly.express as px
import html

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

st.set_page_config(
    page_title="FoodieMap | Customer Sentiment",
    page_icon="🧠",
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
        font-size: 25px;
        font-weight: 800;
        margin-top: 18px;
    }

    .sentiment-card {
        background: white;
        border: 1px solid #E7ECE5;
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(35, 76, 58, 0.05);
    }

    .sentiment-card h3 {
        font-size: 16px;
        color: #52665A !important;
    }

    .sentiment-card h2 {
        font-size: 32px;
        color: #244C3A !important;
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
        padding: 16px;
        border-radius: 15px;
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
    <h1>🧠 Customer Sentiment Analysis</h1>
    <p>
        Understand what customers think about restaurants.
        Analyse reviews and discover customer satisfaction patterns
        using Natural Language Processing.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- LOAD DATA ----------------

reviews = pd.read_csv("reviews.csv")

reviews["restaurant_name"] = (
    reviews["restaurant_name"].fillna("").astype(str).str.strip()
)

reviews["review_text"] = (
    reviews["review_text"].fillna("").astype(str)
)

analyzer = SentimentIntensityAnalyzer()


# ---------------- SENTIMENT ANALYSIS ----------------

def analyse_sentiment(text):

    score = analyzer.polarity_scores(str(text))["compound"]

    if score >= 0.05:
        return "Positive", score

    elif score <= -0.05:
        return "Negative", score

    return "Neutral", score


results = reviews["review_text"].apply(analyse_sentiment)

reviews["sentiment"] = results.apply(lambda x: x[0])
reviews["sentiment_score"] = results.apply(lambda x: x[1])


# ---------------- RESTAURANT FILTER ----------------

st.markdown(
    '<div class="section-heading">🔎 Select Restaurant</div>',
    unsafe_allow_html=True
)

restaurant = st.selectbox(
    "Choose a restaurant to analyse",
    sorted(reviews["restaurant_name"].unique())
)

filtered = reviews[
    reviews["restaurant_name"] == restaurant
]


# ---------------- CALCULATE METRICS ----------------

positive = (filtered["sentiment"] == "Positive").sum()
negative = (filtered["sentiment"] == "Negative").sum()
neutral = (filtered["sentiment"] == "Neutral").sum()

total = len(filtered)


# ---------------- SENTIMENT OVERVIEW ----------------

st.divider()

st.markdown(
    '<div class="section-heading">📊 Customer Sentiment Overview</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("📝 Total Reviews", total)
col2.metric("😊 Positive", positive)
col3.metric("😞 Negative", negative)
col4.metric("😐 Neutral", neutral)


# ---------------- SENTIMENT CHART ----------------

if total > 0:

    sentiment_data = pd.DataFrame({
        "Sentiment": ["Positive", "Negative", "Neutral"],
        "Count": [positive, negative, neutral]
    })

    st.divider()

    st.markdown(
        '<div class="section-heading">📈 Sentiment Distribution</div>',
        unsafe_allow_html=True
    )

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


    # ---------------- INDIVIDUAL REVIEWS ----------------

    st.divider()

    st.markdown(
        '<div class="section-heading">💬 Individual Review Analysis</div>',
        unsafe_allow_html=True
    )

    display_reviews = filtered[
        ["review_text", "sentiment", "sentiment_score"]
    ].copy()

    display_reviews.columns = [
        "Customer Review",
        "Sentiment",
        "Sentiment Score"
    ]

    st.dataframe(
        display_reviews,
        use_container_width=True,
        hide_index=True
    )


    # ---------------- CUSTOMER FEEDBACK ----------------

    positive_percentage = positive / total * 100

    st.divider()

    st.markdown(
        '<div class="section-heading">💡 Overall Customer Feedback</div>',
        unsafe_allow_html=True
    )

    st.metric(
        "Positive Review Percentage",
        f"{positive_percentage:.1f}%"
    )

    st.progress(positive_percentage / 100)

    if positive_percentage >= 60:

        st.success(
            "😊 Customers generally have a positive opinion "
            "of this restaurant."
        )

    elif positive_percentage >= 40:

        st.info(
            "😐 Customer opinions are mixed. "
            "There is room for improvement."
        )

    else:

        st.warning(
            "⚠️ Customer feedback needs attention. "
            "The restaurant should investigate negative reviews."
        )


else:

    st.info("No reviews available for this restaurant yet.")


# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    "<center><p style='color:#52665A;'>"
    "FoodieMap 🍊 | Turning Customer Opinions into Insights."
    "</p></center>",
    unsafe_allow_html=True
)
