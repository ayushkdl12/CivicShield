import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------------------------------------------
# Page
# ---------------------------------------------------

st.set_page_config(
    page_title="CrimeVisionAI Dashboard",
    page_icon="🚨",
    layout="wide"
)

st.title("🚨 CrimeVisionAI CCTV Dashboard")
st.write("Real-Time AI Surveillance Monitoring")

# ---------------------------------------------------
# Database
# ---------------------------------------------------

conn = sqlite3.connect("database/events.db")

df = pd.read_sql_query(
    "SELECT * FROM events ORDER BY id DESC",
    conn
)

conn.close()

# ---------------------------------------------------
# Statistics
# ---------------------------------------------------

total_alerts = len(df)

if total_alerts > 0:

    latest = df.iloc[0]

    latest_time = latest["time"]
    latest_crime = latest["crime"]
    latest_confidence = latest["confidence"]
    latest_image = latest["image"]

else:

    latest_time = "-"
    latest_crime = "-"
    latest_confidence = "-"
    latest_image = ""

# ---------------------------------------------------
# Cards
# ---------------------------------------------------

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Alerts", total_alerts)
c2.metric("Latest Crime", latest_crime)
c3.metric("Confidence", latest_confidence)
c4.metric("Last Alert", latest_time)

st.divider()

# ---------------------------------------------------
# Latest Evidence
# ---------------------------------------------------

st.subheader("📷 Latest Evidence")

if latest_image != "" and Path(latest_image).exists():

    st.image(
        latest_image,
        caption=latest_crime,
        width=700
    )

else:

    st.info("No alert image found.")

st.divider()

# ---------------------------------------------------
# Event Table
# ---------------------------------------------------

st.subheader("📋 Event History")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)