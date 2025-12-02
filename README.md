# Professional CV Maker - ATS-Optimized Resume Generator

A professional-grade web application for creating ATS-optimized resumes tailored for the US job market. Uses advanced LLMs (Gemini, OpenRouter, Groq) to analyze and optimize your CV against target job descriptions.

## Features

### 🎯 Core Functionality

- **CV Upload**: Support for PDF and DOC/DOCX formats
- **Job Description Analysis**: Paste target job descriptions for optimization
- **Multi-LLM Support**: Choose between Gemini, OpenRouter, or Groq
- **ATS Scoring**: Get a percentage-based ATS compatibility score

### 🔍 Advanced Analysis

- **Keyword Matching**:
  - ✅ **Green**: Keywords present in both CV and JD
  - ❌ **Red**: Critical keywords missing from CV
  - ℹ️ **Blue**: Skills in CV but not in JD (kept for breadth)

### ✨ CV Optimization

- **Truthfulness First**: Never invents companies, dates, or metrics
- **Smart Bullet Points**:
  - Yellow highlights: Optimized existing bullets with power verbs
  - Red highlights: NEW suggestions for missing skills (review carefully)
- **Interactive Selection**: Choose which bullets to include
- **Professional PDF Export**: One or two-page optimized resumes

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or download this repository**

   ```bash
   cd cv-maker-app
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Keys**

   ```bash
   # Copy the example environment file
   cp .env.example .env

   # Edit .env and add your API keys
   ```

   Or configure them directly in the app's sidebar (they'll be saved to `.env` automatically).

4. **Get API Keys**
   - **Gemini**: Get free API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - **OpenRouter**: Sign up at [OpenRouter](https://openrouter.ai/) for access to multiple models
   - **Groq**: Get API key from [Groq Console](https://console.groq.com/)

## Usage

### Running the Application

```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

### Step-by-Step Guide

#### 1. Configure LLM Provider (Sidebar)

- Select your preferred LLM provider (Gemini, OpenRouter, or Groq)
- Enter the model name (defaults provided)
- Enter your API key

#### 2. Upload CV and Job Description

- **Left Column**: Upload your CV (PDF or DOCX)
- **Right Column**: Paste the target job description

#### 3. Run ATS Analysis

- Click "🔍 Run ATS Analysis"
- Review your ATS score (0-100%)
- Check keyword analysis:
  - **Green**: Skills you already have
  - **Red**: Missing critical skills
  - **Blue**: Additional skills in your CV

#### 4. Review Optimized CV

- Expand each job section
- Review optimized bullet points:
  - ⚠️ **Yellow boxes**: Enhanced existing bullets
  - ⚠️ **Red boxes**: NEW suggestions (verify truthfulness!)
- Select/deselect bullets using checkboxes
- **IMPORTANT**: Review red-highlighted NEW suggestions carefully

#### 5. Download PDF

- Click "📄 Generate PDF Resume"
- Download your optimized, ATS-friendly resume

## Recommended Models

### Gemini (Google)

- `gemini-1.5-flash` - Fast, cost-effective
- `gemini-1.5-pro` - Higher quality, slower
- `gemini-2.0-flash-exp` - Experimental, latest features

### OpenRouter

- `anthropic/claude-3.5-sonnet` - Excellent for structured output
- `openai/gpt-4-turbo` - High quality
- `meta-llama/llama-3.1-70b-instruct` - Open-source alternative

### Groq (Ultra-Fast Inference)

- `llama-3.3-70b-versatile` - Best balance
- `mixtral-8x7b-32768` - Long context window
- `llama-3.1-8b-instant` - Fastest, lower quality

## Architecture

### Project Structure

```
cv-maker-app/
├── app.py                  # Main Streamlit application
├── cv_parser.py            # PDF/DOCX text extraction
├── cv_generator.py         # LLM-based CV analysis & optimization
├── llm_integrations.py     # Multi-LLM provider support
├── pdf_exporter.py         # Professional PDF generation
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

### Key Components

#### CVParser (`cv_parser.py`)

Extracts text from uploaded CV files using PyPDF2 and python-docx.

#### LLM Integrations (`llm_integrations.py`)

- Unified interface for multiple LLM providers
- Handles API calls and JSON parsing
- Provider classes: `GeminiProvider`, `OpenRouterProvider`, `GroqProvider`

#### CV Generator (`cv_generator.py`)

- Implements the truthfulness-first optimization logic
- Uses detailed system prompt for ATS analysis
- Returns structured JSON with analysis and optimizations

#### PDF Exporter (`pdf_exporter.py`)

- Generates professional, clean PDF resumes
- Uses ReportLab for precise formatting
- Respects 1-2 page limit for US market

## The "Truthfulness Rule"

This application prioritizes **factual accuracy** over ATS score:

### ❌ NEVER Invented:

- Company names or job titles
- Employment dates
- Educational degrees
- Numerical metrics without evidence

### ✅ What IS Optimized:

- Rewriting bullets with power verbs (Engineered, Orchestrated, Deployed)
- Integrating JD keywords into existing experience
- Reordering skills to prioritize JD matches
- Suggesting NEW bullets for missing skills (user must verify truthfulness)

### 🔴 Red Flag System

When you see a bullet marked with:

- `"is_new_suggestion": true` (shown in red/yellow box)

**YOU MUST**:

1. Read the suggestion carefully
2. Ask yourself: "Did I actually do this?"
3. Only check the box if truthful
4. Modify the bullet if partially true

## Tips for Best Results

### For Better ATS Scores

1. **Use Complete Job Descriptions**: Copy the entire JD, including required/preferred qualifications
2. **Update Your CV First**: Include all relevant projects, even small ones
3. **Review Missing Keywords**: Red keywords show gaps - consider adding relevant experience
4. **Verify New Suggestions**: Don't blindly accept red-highlighted bullets

### For Better PDF Output

1. **Select 4-6 Bullets per Job**: Keep it concise for 1-2 page limit
2. **Prioritize Recent Experience**: More bullets for recent jobs
3. **Review Original vs Optimized**: Ensure optimizations sound natural

## Troubleshooting

### "Error reading PDF"

- Try converting to DOCX using Word or Google Docs
- Ensure PDF is not password-protected or scanned image

### "JSON Parsing Error"

- Try a different model (e.g., switch from Gemini to OpenRouter)
- Check if API key is valid
- Some models struggle with strict JSON output

### "API Key Error"

- Verify API key is correct
- Check if you have quota/credits remaining
- Ensure no extra spaces in the API key field

### PDF Generation Issues

- If PDF is too long, deselect some bullet points
- Ensure all special characters in text are supported

## Privacy & Security

- **No Data Storage**: CV and JD are processed in-memory only
- **API Keys**: Never logged or stored permanently
- **Local Processing**: All operations except LLM calls happen locally

## Cost Considerations

### Approximate Costs (per CV analysis):

- **Gemini**: ~$0.01 - $0.05 (very affordable)
- **OpenRouter** (GPT-4): ~$0.50 - $1.00
- **Groq**: Free tier available, very fast

**Tip**: Use Gemini Flash for testing, then switch to premium models for final version.

## License

MIT License - Free for personal and commercial use.

## Support

For issues or questions:

1. Check the Troubleshooting section above
2. Review model-specific documentation
3. Verify API keys and quotas

---

**Built with**: Streamlit, PyPDF2, python-docx, ReportLab, Google Gemini, OpenRouter, Groq
