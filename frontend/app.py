import streamlit as st
import requests
import pandas as pd
import os

# Backend API
API_URL = "http://localhost:8090"

st.set_page_config(page_title="Complaint Triage Dashboard", layout="wide")

st.title("📨 Customer Complaint Triage & Routing Dashboard")

# ---- Health Check ----
st.subheader("🔍 System Status")

try:
    health = requests.get(f"{API_URL}/health").json()
    if health.get("status") == "healthy":
        st.success("✅ Backend API is running and healthy!")
    else:
        st.warning("⚠️ Backend API is reachable but not healthy.")
except Exception:
    st.error("❌ Could not connect to the backend API. Please start it using:")
    st.code("uvicorn backend.main:app --reload --port 8080")
    st.stop()

# ---- Trigger Complaint Processing ----
st.subheader("📧 Process Incoming Emails")

if st.button("Fetch & Process New Complaints"):
    with st.spinner("Fetching unseen emails and processing..."):
        response = requests.post(f"{API_URL}/process_emails/")
        if response.status_code == 200:
            result = response.json()
            st.success(f"✅ Processed {result['processed_count']} new complaints.")
            st.json(result)
        else:
            st.error(f"❌ Error: {response.text}")

# ---- View Processed Complaints ----
st.subheader("📊 Processed Complaints History")

DATA_FILE = os.path.join("data", "complaints.csv")

if os.path.exists(DATA_FILE):
    df = pd.read_csv(DATA_FILE)
    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No complaints have been processed yet.")
else:
    st.info("No complaint data file found. Process some emails first!")

# ---- Optional: JSON Explorer ----
st.subheader("🗂 View Individual Complaint JSON Files")
OUTPUT_FOLDER = os.path.join("output")

if os.path.exists(OUTPUT_FOLDER):
    files = [f for f in os.listdir(OUTPUT_FOLDER) if f.endswith(".json")]
    if files:
        selected = st.selectbox("Select a complaint JSON file", files)
        if selected:
            with open(os.path.join(OUTPUT_FOLDER, selected), "r") as f:
                st.json(f.read())
    else:
        st.info("No complaint JSON files found yet.")
else:
    st.info("Output folder not found.")
