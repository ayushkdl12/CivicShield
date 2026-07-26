import sqlite3
import pandas as pd
import streamlit as st
from pathlib import Path

# ----------------------------------------------------
# Page Configuration
# ----------------------------------------------------

st.set_page_config(
    page_title="CrimeVisionAI Dashboard",
    page_icon="🚨",
    layout="wide"
)

st.title("🚨 CrimeVisionAI CCTV Dashboard")
st.write("Real-Time AI Surveillance Monitoring System")

# ----------------------------------------------------
# Load Database
# ----------------------------------------------------

DB_PATH = "database/events.db"

try:
    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        "SELECT * FROM events ORDER BY id DESC",
        conn
    )

    conn.close()

except Exception as e:

    st.error(f"Database Error: {e}")
    st.stop()

# ----------------------------------------------------
# Statistics
# ----------------------------------------------------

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

# ----------------------------------------------------
# Dashboard Cards
# ----------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Alerts",
        total_alerts
    )

with col2:
    st.metric(
        "Latest Crime",
        latest_crime
    )

with col3:
    st.metric(
        "Confidence",
        latest_confidence
    )

with col4:
    st.metric(
        "Last Alert",
        latest_time
    )

st.divider()

# ----------------------------------------------------
# Latest Evidence
# ----------------------------------------------------

st.subheader("📸 Latest Evidence")

if latest_image != "" and Path(latest_image).exists():

    st.image(
        latest_image,
        width=700,
        caption=latest_crime
    )

else:

    st.info("No evidence image available.")

st.divider()

# ----------------------------------------------------
# Event History
# ----------------------------------------------------

st.subheader("📋 Event History")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)