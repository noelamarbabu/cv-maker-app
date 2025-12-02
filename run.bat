@echo off
echo Starting Professional CV Maker...
echo.

REM Check if virtual environment exists and activate it
if exist venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Run the Streamlit app
streamlit run app.py
