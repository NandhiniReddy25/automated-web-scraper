import streamlit as st
import requests
import pandas as pd
import sqlite3
from bs4 import BeautifulSoup

# ---------------- PAGE CONFIG ---------------- #
st.set_page_config(
    page_title="Automated Web Scraper",
    page_icon="📰",
    layout="wide"
)

# ---------------- DATABASE ---------------- #
conn = sqlite3.connect("quotes.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS quotes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quote TEXT,
    author TEXT
)
""")

conn.commit()

# ---------------- SIDEBAR ---------------- #
st.sidebar.title("📰 Web Scraper Menu")
st.sidebar.markdown("### Automated Web Scraper")
st.sidebar.markdown("---")
st.sidebar.info("""
**Technologies Used**

- Python
- Streamlit
- Requests
- BeautifulSoup
- Pandas
- SQLite
""")

# ---------------- TITLE ---------------- #
st.title("📰 Automated Web Scraper")
st.write("Scrape quotes from a website and store them in a SQLite database.")

st.markdown("<br>", unsafe_allow_html=True)

# ---------------- WEBSITE URL ---------------- #
url = st.text_input(
    "Enter Website URL",
    value="https://quotes.toscrape.com/"
)

scrape = st.button("🚀 Scrape Quotes")

if scrape:

    try:
        response = requests.get(url)

        if response.status_code == 200:

            st.success("✅ Website loaded successfully!")

            soup = BeautifulSoup(response.text, "html.parser")

            quotes = soup.find_all("div", class_="quote")

            data = []

            for quote in quotes:

                text = quote.find("span", class_="text").text
                author = quote.find("small", class_="author").text

                data.append({
                    "Quote": text,
                    "Author": author
                })

                # Save to SQLite
                cursor.execute(
                    "INSERT INTO quotes (quote, author) VALUES (?, ?)",
                    (text, author)
                )

            conn.commit()

            df = pd.DataFrame(data)

            # Total Records
            cursor.execute("SELECT COUNT(*) FROM quotes")
            total_records = cursor.fetchone()[0]

            st.markdown("<br>", unsafe_allow_html=True)
            st.divider()

            # ---------------- STATISTICS ---------------- #
            st.subheader("📊 Scraping Summary")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Quotes Scraped", len(df))

            with col2:
                st.metric("Records in Database", total_records)

            with col3:
                st.metric("Website Status", "Success ✅")

            st.markdown("<br>", unsafe_allow_html=True)
            st.divider()

            # ---------------- TABLE ---------------- #
            st.subheader("📋 Scraped Quotes")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.markdown("<br>", unsafe_allow_html=True)

            # ---------------- DOWNLOAD CSV ---------------- #
            csv = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                "📥 Download Quotes as CSV",
                csv,
                file_name="quotes.csv",
                mime="text/csv"
            )

        else:
            st.error("❌ Unable to load website.")

    except Exception:
        st.error("❌ Invalid URL or Internet Connection Error.")

# ---------------- DATABASE SECTION ---------------- #

st.markdown("<br>", unsafe_allow_html=True)
st.divider()

st.subheader("🗄️ Database Options")

col1, col2 = st.columns(2)

with col1:

    if st.button("📂 View Database"):

        db_df = pd.read_sql_query(
            "SELECT * FROM quotes",
            conn
        )

        st.write("### Stored Quotes")

        st.dataframe(
            db_df,
            use_container_width=True,
            hide_index=True
        )

with col2:

    if st.button("🗑️ Clear Database"):

        cursor.execute("DELETE FROM quotes")
        conn.commit()

        st.success("Database cleared successfully!")

# ---------------- FOOTER ---------------- #

st.markdown("---")
st.caption("Developed using Python, Streamlit, BeautifulSoup, Requests & SQLite")