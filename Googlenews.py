"""
Streamlit App: Bluechip Fund News Tracker
Fetches recent news (1 week / 1 month / 3 months / 6 months)
using NewsAPI.org
"""

import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta

# ------------------------------------------------------------
# Streamlit Page Setup
# ------------------------------------------------------------
st.set_page_config(page_title="Bluechip Fund News", layout="wide")
st.title("📰 Bluechip Fund News Tracker")

st.markdown(
    """
Search and explore recent **Bluechip Fund** news by time period.
You’ll need a free API key from [https://newsapi.org](https://newsapi.org).
"""
)

# ------------------------------------------------------------
# Sidebar Inputs
# ------------------------------------------------------------
st.sidebar.header("🔧 Settings")

api_key = st.sidebar.text_input(
    "Enter your NewsAPI Key",
    type="password",
    help="Get your free API key from https://newsapi.org"
)

query = st.sidebar.text_input("Search Query", value="Bluechip Fund")

time_period = st.sidebar.selectbox(
    "Select Time Period",
    ["1 week", "1 month", "3 months", "6 months"]
)

page_size = st.sidebar.slider("Max results", 10, 100, 50, 10)

# ------------------------------------------------------------
# Helper Functions
# ------------------------------------------------------------
def get_from_date(period: str) -> str:
    now = datetime.utcnow()
    if period == "1 week":
        delta = timedelta(days=7)
    elif period == "1 month":
        delta = timedelta(days=30)
    elif period == "3 months":
        delta = timedelta(days=90)
    elif period == "6 months":
        delta = timedelta(days=180)
    else:
        delta = timedelta(days=7)
    return (now - delta).strftime("%Y-%m-%d")


def fetch_news(query: str, from_date: str, api_key: str, page_size: int = 50):
    """Fetch articles using NewsAPI."""
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "from": from_date,
        "sortBy": "publishedAt",
        "language": "en",
        "pageSize": page_size
    }

    headers = {"X-Api-Key": api_key}

    resp = requests.get(url, params=params, headers=headers, timeout=20)
    if resp.status_code != 200:
        raise RuntimeError(f"NewsAPI error {resp.status_code}: {resp.text}")

    data = resp.json()
    if data.get("status") != "ok":
        raise RuntimeError(f"NewsAPI returned error: {data.get('message')}")
    return data.get("articles", [])


def to_dataframe(articles):
    """Convert article list to dataframe."""
    df = pd.DataFrame([
        {
            "Published": a.get("publishedAt", "")[:10],
            "Source": a.get("source", {}).get("name", ""),
            "Title": a.get("title", ""),
            "Description": a.get("description", ""),
            "URL": a.get("url", "")
        }
        for a in articles
    ])
    if not df.empty:
        df["Published"] = pd.to_datetime(df["Published"], errors="coerce")
        df = df.sort_values("Published", ascending=False)
    return df


# ------------------------------------------------------------
# Fetch Button
# ------------------------------------------------------------
if st.button("🔍 Fetch News"):
    if not api_key:
        st.error("⚠️ Please enter your NewsAPI key in the sidebar.")
    else:
        try:
            from_date = get_from_date(time_period)
            st.info(f"Fetching articles about **{query}** from **{from_date}**...")
            articles = fetch_news(query, from_date, api_key, page_size)
            df = to_dataframe(articles)

            if df.empty:
                st.warning("No articles found. Try widening your time period.")
            else:
                st.success(f"Found {len(df)} articles ✅")

                # Show table
                st.dataframe(df, use_container_width=True, height=400)

                # Download CSV
                csv = df.to_csv(index=False)
                st.download_button(
                    "Download CSV",
                    csv,
                    file_name=f"news_{query.replace(' ', '_')}.csv",
                    mime="text/csv"
                )

                # Preview first article
                st.markdown("---")
                st.subheader("🗞️ Top Article Preview")
                top = df.iloc[0]
                st.markdown(f"**{top['Title']}**  \n*{top['Source']} — {top['Published'].date()}*")
                st.write(top["Description"])
                st.markdown(f"[🔗 Read Full Article]({top['URL']})")

        except Exception as e:
            st.error(f"Error fetching articles:\n\n{e}")

# ------------------------------------------------------------
# Footer
# ------------------------------------------------------------
st.markdown("---")
st.caption("Developed using Streamlit + NewsAPI.org | Example: Bluechip Fund News")
