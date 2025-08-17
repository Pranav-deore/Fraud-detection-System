#!/usr/bin/env python3
"""
Launch script for the Fraud Detection System Web Application
"""

import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'streamlit',
        'pandas', 
        'scikit-learn',
        'plotly',
        'numpy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n💡 Install missing packages with:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False
    
    print("✅ All required packages are installed")
    return True

def check_model_files():
    """Check if model files exist"""
    model_paths = [
        Path("models/random_forest_fraud.pkl"),
        Path("models/logistic_regression_fraud.pkl"),
        Path("creditcard.pkl")
    ]
    
    existing_models = []
    for path in model_paths:
        if path.exists():
            existing_models.append(str(path))
    
    if existing_models:
        print(f"✅ Found {len(existing_models)} model file(s):")
        for model in existing_models:
            print(f"   - {model}")
    else:
        print("⚠️  No model files found")
        print("   Expected: models/random_forest_fraud.pkl, models/logistic_regression_fraud.pkl, or creditcard.pkl")
        print("   The app will show an error but you can still explore the interface")
    
    return len(existing_models) > 0

def launch_app():
    """Launch the Streamlit application"""
    print("\n🚀 Launching Fraud Detection System...")
    print("   Opening browser at: http://localhost:8501")
    print("   Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        # Launch Streamlit app
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port", "8501",
            "--server.headless", "false"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error launching application: {e}")

def main():
    """Main function"""
    print("💳 Fraud Detection System - Web Application")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check model files
    check_model_files()
    
    # Launch app
    launch_app()

if __name__ == "__main__":
    main()
