import streamlit as st
import joblib
import os
from pathlib import Path

from config import UI_CONFIG, MODEL_PATHS
from dashboard import FraudDetectionDashboard

# Page configuration
st.set_page_config(**UI_CONFIG)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .success-box {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        color: #155724;
    }
    .warning-box {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        color: #856404;
    }
    .danger-box {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        color: #721c24;
    }
</style>
""", unsafe_allow_html=True)

def load_model_with_fallback():
    """Load the trained model with graceful fallbacks"""
    for path in MODEL_PATHS:
        if path.exists():
            try:
                loaded = joblib.load(path)
                if hasattr(loaded, "predict"):
                    return loaded, str(path)
            except Exception:
                continue
    return None, None

def main():
    """Main application function"""
    # Load the trained model
    model, model_path = load_model_with_fallback()
    
    # Create and run the dashboard
    dashboard = FraudDetectionDashboard(model, model_path)
    dashboard.run()

if __name__ == "__main__":
    main()