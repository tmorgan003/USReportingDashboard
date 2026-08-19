@echo off
cd /d "%~dp0"
start "US Reporting Dashboard" venv\Scripts\python.exe -m streamlit run Home.py
timeout /t 5 /nobreak >nul
start http://localhost:8501
