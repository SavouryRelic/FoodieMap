
import streamlit as st
import pandas as pd
import plotly.express as px

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

st.set_page_config(
    page_title="FoodieMap - Sentiment Analysis",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 FoodieMap - Customer Sentiment Analysis")

st.write(
    "Understand customer opinions about restaurants "
    "through Natural Language Processing."
)

reviews = pd.read_csv("reviews.csv")

analyzer = SentimentIntensityAnalyzer()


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

restaurant = st.selectbox(
    "Select a Restaurant",
    sorted(reviews["restaurant_name"].unique())
)

filtered = reviews[
    reviews["restaurant_name"] == restaurant
]

positive = (filtered["sentiment"] == "Positive").sum()
negative = (filtered["sentiment"] == "Negative").sum()
neutral = (filtered["sentiment"] == "Neutral").sum()

total = len(filtered)

st.subheader("Customer Sentiment Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Reviews", total)
col2.metric("Positive", positive)
col3.metric("Negative", negative)
col4.metric("Neutral", neutral)

if total > 0:

    sentiment_data = pd.DataFrame({
        "Sentiment": ["Positive", "Negative", "Neutral"],
        "Count": [positive, negative, neutral]
    })

    st.subheader("Sentiment Distribution")

    fig = px.pie(
        sentiment_data,
        names="Sentiment",
        values="Count",
        title="Customer Opinion Distribution",
        hole=0.4
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Individual Review Analysis")

    st.dataframe(
        filtered[
            ["review_text", "sentiment", "sentiment_score"]
        ],
        use_container_width=True
    )

    positive_percentage = positive / total * 100

    st.subheader("Overall Customer Feedback")

    if positive_percentage >= 60:

        st.success(
            "Customers generally have a positive opinion "
            "of this restaurant."
        )

    elif positive_percentage >= 40:

        st.info(
            "Customer opinions are mixed. "
            "There is room for improvement."
        )

    else:

        st.warning(
            "Customer feedback needs attention. "
            "The restaurant should investigate negative reviews."
        )
