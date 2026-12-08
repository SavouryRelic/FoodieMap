
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="FoodieMap - Social Media Insights",
    page_icon="📱",
    layout="wide"
)

st.title("📱 Social Media Insights")

st.write(
    "Explore restaurant experiences through publicly available "
    "social media content."
)

social = pd.read_csv("social_media.csv")

social["restaurant_name"] = social["restaurant_name"].fillna("").str.strip()

restaurant = st.selectbox(
    "Select a Restaurant",
    sorted(social["restaurant_name"].unique())
)

filtered = social[
    social["restaurant_name"] == restaurant
]

st.subheader(f"Social Media Content: {restaurant}")

if filtered.empty:
    st.info("No social media content available yet.")

else:
    col1, col2 = st.columns(2)

    col1.metric("Total Posts", len(filtered))

    col2.metric(
        "Platforms",
        filtered["platform"].nunique()
    )

    for _, post in filtered.iterrows():

        with st.container(border=True):

            st.subheader(post["title"])

            st.write("Platform:", post["platform"])
            st.write("Creator:", post["creator"])
            st.write("Caption:", post["caption"])

            url = str(post["video_url"]).strip()

            if url and url.lower() != "nan":

                if post["platform"].lower() == "youtube":
                    st.video(url)

                else:
                    st.link_button(
                        "View Instagram Post",
                        url
                    )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Views",
                int(post["views"]) if pd.notna(post["views"]) else 0
            )

            col2.metric(
                "Likes",
                int(post["likes"]) if pd.notna(post["likes"]) else 0
            )

            col3.metric(
                "Comments",
                int(post["comments"]) if pd.notna(post["comments"]) else 0
            )
