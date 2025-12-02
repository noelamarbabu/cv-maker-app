#!/bin/bash

echo "Starting Professional CV Maker..."
echo ""

# Check if virtual environment exists and activate it
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Run the Streamlit app
streamlit run app.py
