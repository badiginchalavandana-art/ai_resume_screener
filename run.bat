@echo off
echo.
echo =============================================
echo   AI Resume Screener - Setup and Launch
echo =============================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo [1/3] Installing dependencies...
pip install -r requirements.txt --quiet

echo [2/3] Running tests to verify setup...
python tests/test_scorer.py

echo [3/3] Launching Streamlit dashboard...
echo.
echo  Open your browser at: http://localhost:8501
echo  Press Ctrl+C to stop the server
echo.
streamlit run streamlit_app.py
pause
