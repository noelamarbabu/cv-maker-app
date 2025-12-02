@echo off
echo ==========================================
echo   Professional CV Maker - Installation
echo ==========================================
echo.

REM Check Python version
echo Checking Python version...
python --version

REM Create virtual environment (optional but recommended)
echo.
set /p create_venv="Create virtual environment? (recommended) [y/N]: "

if /i "%create_venv%"=="y" (
    echo Creating virtual environment...
    python -m venv venv

    echo Activating virtual environment...
    call venv\Scripts\activate.bat

    echo Virtual environment created and activated!
    echo To activate it later, run: venv\Scripts\activate.bat
)

REM Install dependencies
echo.
echo Installing dependencies...
pip install -r requirements.txt

REM Check installation
echo.
echo Verifying installation...
python -c "import streamlit; import PyPDF2; import docx; print('All core packages installed successfully!')"

echo.
echo ==========================================
echo   Installation Complete!
echo ==========================================
echo.
echo To run the application:
echo   1. (If using venv) venv\Scripts\activate.bat
echo   2. streamlit run app.py
echo.
echo Get your API keys:
echo   - Gemini: https://makersuite.google.com/app/apikey
echo   - OpenRouter: https://openrouter.ai/
echo   - Groq: https://console.groq.com/
echo.
pause
