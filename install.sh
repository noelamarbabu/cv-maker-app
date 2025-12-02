#!/bin/bash

echo "=========================================="
echo "  Professional CV Maker - Installation"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Create virtual environment (optional but recommended)
echo ""
read -p "Create virtual environment? (recommended) [y/N]: " create_venv

if [[ $create_venv =~ ^[Yy]$ ]]; then
    echo "Creating virtual environment..."
    python3 -m venv venv

    echo "Activating virtual environment..."
    source venv/bin/activate

    echo "Virtual environment created and activated!"
    echo "To activate it later, run: source venv/bin/activate"
fi

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Check installation
echo ""
echo "Verifying installation..."
python3 -c "import streamlit; import PyPDF2; import docx; print('✓ All core packages installed successfully!')"

echo ""
echo "=========================================="
echo "  Installation Complete!"
echo "=========================================="
echo ""
echo "To run the application:"
echo "  1. (If using venv) source venv/bin/activate"
echo "  2. streamlit run app.py"
echo ""
echo "Get your API keys:"
echo "  - Gemini: https://makersuite.google.com/app/apikey"
echo "  - OpenRouter: https://openrouter.ai/"
echo "  - Groq: https://console.groq.com/"
echo ""
