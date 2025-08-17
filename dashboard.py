"""
Dashboard component for the Fraud Detection System
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import os
from typing import Optional, Dict, Any

from utils import (
    validate_csv_data, 
    prepare_data_for_prediction, 
    calculate_risk_metrics,
    create_prediction_visualizations,
    generate_summary_report,
    format_file_size
)

class FraudDetectionDashboard:
    def __init__(self, model, model_path: str):
        self.model = model
        self.model_path = model_path
        
    def render_sidebar(self):
        """Render the sidebar with settings and information"""
        with st.sidebar:
            st.title("🔧 Settings")
            st.write("---")
            
            if self.model_path:
                st.success(f"✅ Model loaded: {os.path.basename(self.model_path)}")
            else:
                st.error("❌ No model found")
            
            st.write("---")
            st.write("**About**")
            st.write("This fraud detection system uses machine learning to identify potentially fraudulent credit card transactions.")
            
            st.write("---")
            st.write("**Instructions**")
            st.write("1. Upload a CSV file with transaction data")
            st.write("2. Review the predictions")
            st.write("3. Download results")
            
            st.write("---")
            st.write("**Expected Format**")
            st.write("CSV with columns: V1, V2, V3, ..., V28, Amount")
            st.write("Optional: 'Class' column for evaluation")
    
    def render_header(self):
        """Render the main header"""
        st.markdown(
            '<div class="main-header">'
            '<h1>💳 Fraud Detection System</h1>'
            '<p>Advanced Machine Learning for Transaction Security</p>'
            '</div>',
            unsafe_allow_html=True
        )
    
    def render_upload_section(self):
        """Render the file upload section"""
        st.header("📁 Data Upload")
        uploaded_file = st.file_uploader(
            "Choose a CSV file with transaction data",
            type=["csv"],
            help="Upload a CSV file containing transaction features (V1, V2, V3, etc.)"
        )
        return uploaded_file
    
    def render_data_info(self, data: pd.DataFrame, uploaded_file):
        """Render data information and statistics"""
        # Display data info
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Transactions", len(data))
        
        with col2:
            st.metric("Features", len(data.columns))
        
        with col3:
            st.metric("File Size", format_file_size(uploaded_file.size))
        
        with col4:
            st.metric("Upload Time", datetime.now().strftime("%H:%M:%S"))
        
        # Show data preview
        st.subheader("📊 Data Preview")
        st.dataframe(data.head(10), use_container_width=True)
        
        # Data statistics
        if st.checkbox("Show Data Statistics"):
            st.subheader("📈 Data Statistics")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Numerical Summary**")
                st.dataframe(data.describe())
            
            with col2:
                st.write("**Data Types**")
                st.dataframe(data.dtypes.to_frame('Type'))
    
    def render_predictions(self, data: pd.DataFrame):
        """Render the prediction results and visualizations"""
        st.header("🔮 Fraud Predictions")
        
        # Prepare data for prediction
        features_df, actual_labels = prepare_data_for_prediction(data)
        
        # Make predictions
        with st.spinner("Analyzing transactions..."):
            predictions = self.model.predict(features_df)
            prediction_probs = None
            
            if hasattr(self.model, "predict_proba"):
                try:
                    prediction_probs = self.model.predict_proba(features_df)[:, 1]
                except Exception:
                    prediction_probs = None
        
        # Calculate metrics
        metrics = calculate_risk_metrics(predictions, prediction_probs)
        
        # Display metrics
        self._render_metrics(metrics)
        
        # Add predictions to dataframe
        results_df = data.copy()
        results_df['Fraud Prediction'] = predictions
        results_df['Fraud Prediction'] = results_df['Fraud Prediction'].map({0: 'Legitimate', 1: 'Fraudulent'})
        
        if prediction_probs is not None:
            results_df['Fraud Probability'] = prediction_probs
        
        # Display results
        st.subheader("📋 Detailed Results")
        st.dataframe(results_df, use_container_width=True)
        
        # Create visualizations
        self._render_visualizations(metrics, prediction_probs)
        
        # Risk analysis
        self._render_risk_analysis(metrics)
        
        # Download section
        self._render_download_section(results_df, metrics)
        
        return results_df, metrics
    
    def _render_metrics(self, metrics: Dict[str, Any]):
        """Render the key metrics in columns"""
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Transactions", metrics["total_transactions"])
        
        with col2:
            st.metric("Legitimate", metrics["legitimate_count"], 
                     delta=f"{(metrics['legitimate_count']/metrics['total_transactions'])*100:.1f}%")
        
        with col3:
            st.metric("Fraudulent", metrics["fraud_count"], 
                     delta=f"{metrics['fraud_rate']:.1f}%")
        
        with col4:
            st.metric("Risk Level", metrics["risk_level"], delta=metrics["risk_icon"])
    
    def _render_visualizations(self, metrics: Dict[str, Any], probabilities: Optional[np.ndarray]):
        """Render the visualization charts"""
        st.subheader("📊 Analysis Visualizations")
        
        figures = create_prediction_visualizations(metrics, probabilities)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(figures["distribution"], use_container_width=True)
        
        with col2:
            if "probabilities" in figures:
                st.plotly_chart(figures["probabilities"], use_container_width=True)
            else:
                st.plotly_chart(figures["counts"], use_container_width=True)
    
    def _render_risk_analysis(self, metrics: Dict[str, Any]):
        """Render the risk analysis section"""
        st.subheader("⚠️ Risk Analysis")
        
        fraud_rate = metrics["fraud_rate"]
        risk_level = metrics["risk_level"]
        
        if risk_level == "HIGH":
            st.markdown(
                f'<div class="danger-box">'
                f'<strong>High Risk Alert:</strong> Fraud rate is {fraud_rate:.1f}%. '
                f'Immediate attention required.</div>',
                unsafe_allow_html=True
            )
        elif risk_level == "MEDIUM":
            st.markdown(
                f'<div class="warning-box">'
                f'<strong>Medium Risk:</strong> Fraud rate is {fraud_rate:.1f}%. '
                f'Monitor closely.</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'<div class="success-box">'
                f'<strong>Low Risk:</strong> Fraud rate is {fraud_rate:.1f}%. '
                f'Normal operations.</div>',
                unsafe_allow_html=True
            )
    
    def _render_download_section(self, results_df: pd.DataFrame, metrics: Dict[str, Any]):
        """Render the download section"""
        st.subheader("💾 Download Results")
        
        col1, col2 = st.columns(2)
        
        with col1:
            csv = results_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                "📥 Download CSV",
                csv,
                f"fraud_predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                "text/csv",
                help="Download the complete results with predictions"
            )
        
        with col2:
            # Summary report
            summary = generate_summary_report(metrics, os.path.basename(self.model_path))
            
            st.download_button(
                "📄 Download Summary",
                summary,
                f"fraud_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                "text/plain",
                help="Download a summary report"
            )
    
    def render_footer(self):
        """Render the footer"""
        st.markdown("---")
        st.markdown(
            "<div style='text-align: center; color: #666;'>"
            "🔒 Secure • 🚀 Fast • 📊 Accurate<br>"
            "Fraud Detection System v2.0"
            "</div>",
            unsafe_allow_html=True
        )
    
    def run(self):
        """Main method to run the dashboard"""
        self.render_sidebar()
        self.render_header()
        
        uploaded_file = self.render_upload_section()
        
        if uploaded_file is not None:
            try:
                # Read and validate data
                data = pd.read_csv(uploaded_file)
                
                # Validate data
                is_valid, error_message = validate_csv_data(data)
                if not is_valid:
                    st.error(f"❌ Data validation failed: {error_message}")
                    return
                
                # Show data info
                self.render_data_info(data, uploaded_file)
                
                # Make predictions if model is available
                if self.model is not None:
                    self.render_predictions(data)
                else:
                    st.error("❌ Model not available. Please ensure a trained model is loaded.")
            
            except Exception as e:
                st.error(f"❌ Error processing file: {str(e)}")
                st.write("Please ensure the file is a valid CSV with the expected format.")
        
        self.render_footer()
