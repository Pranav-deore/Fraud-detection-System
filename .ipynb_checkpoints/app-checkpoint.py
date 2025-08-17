import streamlit as st
import pandas as pd
import joblib

# Load the trained model
model = joblib.load("models/random_forest_fraud.pkl")

# Title
st.title("💳 Fraud Detection System")
st.write("Upload transaction data and get fraud predictions instantly.")

# File uploader
uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

if uploaded_file is not None:
    # Read data
    data = pd.read_csv(uploaded_file)

    st.subheader("Uploaded Data")
    st.write(data.head())

    # Check if 'Class' column exists (optional)
    if 'Class' in data.columns:
        X = data.drop('Class', axis=1)
    else:
        X = data
    
    # Prediction
    predictions = model.predict(X)
    prediction_probs = model.predict_proba(X)[:, 1]

    # Add results to dataframe
    data['Fraud Prediction'] = predictions
    data['Fraud Probability'] = prediction_probs

    # Show results
    st.subheader("Prediction Results")
    st.write(data)

    # Download option
    csv = data.to_csv(index=False).encode('utf-8')
    st.download_button(
        "Download Predictions",
        csv,
        "fraud_predictions.csv",
        "text/csv"
    )