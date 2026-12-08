
import streamlit as st
import pandas as pd
import html

st.set_page_config(
    page_title="FoodieMap | Social Media Insights",
    page_icon="📱",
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
    }

    .post-card {
        background: linear-gradient(120deg, #FFFFFF, #FFF6F0);
        border: 1px solid #F2D9CC;
        border-left: 6px solid #F0784E;
        border-radius: 18px;
        padding: 23px;
        margin-bottom: 15px;
        box-shadow: 0 4px 14px rgba(35, 76, 58, 0.06);
    }

    .post-title {
        color: #244C3A !important;
        font-size: 21px;
        font-weight: 800;
    }

    .post-info {
        color: #52665A !important;
        font-size: 14px;
    }

    .platform-tag {
        background: #DFF1E3;
        color: #286345 !important;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 12px;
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
        padding: 16px;
        border-radius: 15px;
    }

    [data-testid="stMetricValue"] {
        color: #244C3A !important;
    }

    [data-testid="stMetricLabel"] {
        color: #52665A !important;
    }

    .stButton > button,
    .stLinkButton > a {
        background-color: #F0784E;
        color: white !important;
        border-radius: 10px;
        border: none;
        font-weight: 600;
    }

    hr {
        border-color: #F1D7C9;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HERO ----------------

st.markdown("""
<div class="hero">
    <h1>📱 Social Food Stories</h1>
    <p>
        Discover restaurant experiences, explore food creators
        and see what is being shared across social media.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- LOAD DATA ----------------

social = pd.read_csv("social_media.csv")

social["restaurant_name"] = (
    social["restaurant_name"].fillna("").astype(str).str.strip()
)

for col in ["platform", "creator", "title", "caption", "video_url"]:
    social[col] = social[col].fillna("").astype(str).str.strip()

for col in ["views", "likes", "comments"]:
    social[col] = pd.to_numeric(
        social[col], errors="coerce"
    ).fillna(0)


# ---------------- FILTERS ----------------

st.markdown(
    '<div class="section-heading">🔎 Explore Content</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:
    restaurant = st.selectbox(
        "🍽️ Select a Restaurant",
        sorted(social["restaurant_name"].unique())
    )

with col2:
    platforms = ["All"] + sorted(social["platform"].unique().tolist())

    platform = st.selectbox(
        "📱 Select a Platform",
        platforms
    )


filtered = social[
    social["restaurant_name"] == restaurant
]

if platform != "All":
    filtered = filtered[
        filtered["platform"].str.lower() == platform.lower()
    ]


# ---------------- OVERVIEW ----------------

st.divider()

st.markdown(
    '<div class="section-heading">📊 Content Overview</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

col1.metric("📝 Total Posts", len(filtered))
col2.metric("📱 Platforms", filtered["platform"].nunique())
col3.metric("👥 Creators", filtered["creator"].nunique())

st.divider()


# ---------------- SOCIAL MEDIA POSTS ----------------

st.markdown(
    f'<div class="section-heading">✨ Content for {html.escape(restaurant)}</div>',
    unsafe_allow_html=True
)

if filtered.empty:

    st.info("No social media content available for these filters yet.")

else:

    for _, post in filtered.iterrows():

        title = html.escape(str(post["title"]))
        creator = html.escape(str(post["creator"]))
        caption = html.escape(str(post["caption"]))
        platform_name = html.escape(str(post["platform"]))

        st.markdown(f"""
        <div class="post-card">
            <div class="post-title">🎬 {title}</div>
            <br>
            <span class="platform-tag">{platform_name}</span>
            <p class="post-info">👤 Creator: {creator}</p>
            <p class="post-info">💬 {caption}</p>
        </div>
        """, unsafe_allow_html=True)

        url = str(post["video_url"]).strip()

        if url and url.lower() != "nan":

            if post["platform"].lower() == "youtube":
                st.video(url)

            elif post["platform"].lower() == "instagram":
                st.link_button(
                    "📸 View Instagram Post",
                    url
                )

        else:
            st.caption("🔗 No public post link has been added yet.")

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric("👀 Views", f'{int(post["views"]):,}')
        metric2.metric("❤️ Likes", f'{int(post["likes"]):,}')
        metric3.metric("💬 Comments", f'{int(post["comments"]):,}')

        st.write("")


# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    "<center><p style='color:#52665A;'>"
    "FoodieMap 🍊 | Discover. Explore. Share."
    "</p></center>",
    unsafe_allow_html=True
)
