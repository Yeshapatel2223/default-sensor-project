import streamlit as st
import pandas as pd
import pickle
import numpy as np

# Load model
model = pickle.load(open("sensor_model.pkl", "rb"))

st.title("🔧 Sensor Fault Detection Dashboard")
st.write("Upload a CSV file to check sensor health status.")

uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.write(" Uploaded Data")
    st.dataframe(df)

    # Predictions
    predictions = model.predict(df)
    df["Prediction"] = ["Healthy" if p == 1 else "Faulty" for p in predictions]

    st.write("Prediction Results")
    st.dataframe(df)

    # Stats
    healthy = (df["Prediction"] == "Healthy").sum()
    faulty = (df["Prediction"] == "Faulty").sum()

    st.write("Summary")
    col1, col2 = st.columns(2)
    col1.metric("Healthy Sensors", healthy)
    col2.metric("Faulty Sensors", faulty)

    # Visualization
    st.write("Fault Distribution")
    st.bar_chart(df["Prediction"].value_counts())

    # Download file
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download Results CSV", csv, "predictions.csv")
