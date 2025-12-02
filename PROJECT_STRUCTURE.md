# Professional CV Maker - Project Structure

## 📁 Directory Layout

```
cv-maker-app/
│
├── 📄 app.py                      # Main Streamlit application (15KB)
│   └─ Entry point, UI rendering, workflow orchestration
│
├── 🔧 Core Modules
│   ├── cv_parser.py              # PDF/DOCX text extraction (1.6KB)
│   ├── cv_generator.py           # LLM-based CV analysis (5.7KB)
│   ├── llm_integrations.py       # Multi-provider LLM support (5.5KB)
│   └── pdf_exporter.py           # Professional PDF generation (6.9KB)
│
├── 📚 Documentation
│   ├── README.md                 # Comprehensive documentation (7.4KB)
│   ├── QUICKSTART.md             # 5-minute setup guide (3.0KB)
│   ├── FEATURES.md               # Complete feature checklist (6.5KB)
│   └── PROJECT_STRUCTURE.md      # This file
│
├── 🚀 Installation & Running
│   ├── install.sh                # Mac/Linux installer (1.5KB)
│   ├── install.bat               # Windows installer (1.4KB)
│   ├── run.sh                    # Mac/Linux runner
│   ├── run.bat                   # Windows runner
│   └── requirements.txt          # Python dependencies
│
├── 📝 Examples & References
│   ├── sample_output.json        # Example LLM response format (8.2KB)
│   └── .gitignore                # Git ignore rules
│
└── 🔒 Security
    └── .gitignore                # Prevents API key commits
```

## 🔗 Module Dependencies

```
app.py
├── imports cv_parser.CVParser
│   └── uses PyPDF2, python-docx
├── imports cv_generator.CVGenerator
│   └── imports llm_integrations.LLMManager
│       ├── GeminiProvider → google.generativeai
│       ├── OpenRouterProvider → openai (OpenRouter API)
│       └── GroqProvider → groq
└── imports pdf_exporter.PDFExporter
    └── uses reportlab
```

## 📊 Data Flow

```
┌─────────────────┐
│  User Uploads   │
│  CV (PDF/DOCX)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   CVParser      │
│  Extracts Text  │
└────────┬────────┘
         │
         ├─────────────────────┐
         │                     │
         ▼                     ▼
┌─────────────────┐   ┌─────────────────┐
│ Job Description │   │   LLM Config    │
│   (User Input)  │   │ (API Key/Model) │
└────────┬────────┘   └────────┬────────┘
         │                     │
         └──────────┬──────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │   CVGenerator       │
         │  (LLM Analysis)     │
         └──────────┬──────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │   Analysis JSON     │
         │ • ATS Score         │
         │ • Keywords          │
         │ • Optimized Bullets │
         └──────────┬──────────┘
                    │
                    ├────────────────────┐
                    │                    │
                    ▼                    ▼
         ┌──────────────────┐  ┌─────────────────┐
         │  Streamlit UI    │  │  PDFExporter    │
         │  (Interactive)   │  │ (Generate PDF)  │
         └──────────────────┘  └─────────┬───────┘
                                         │
                                         ▼
                              ┌──────────────────┐
                              │  Download PDF    │
                              │ (Optimized CV)   │
                              └──────────────────┘
```

## 🏗️ Architecture Patterns

### 1. **Separation of Concerns**
- **UI Layer** (`app.py`): Streamlit components, user interaction
- **Business Logic** (`cv_generator.py`): Analysis and optimization logic
- **Data Access** (`llm_integrations.py`): LLM API communication
- **Utilities** (`cv_parser.py`, `pdf_exporter.py`): File I/O operations

### 2. **Strategy Pattern** (LLM Providers)
```python
LLMManager.get_provider(name, api_key, model)
    ├── GeminiProvider
    ├── OpenRouterProvider
    └── GroqProvider
```

### 3. **Single Responsibility**
- `CVParser`: Only handles file → text conversion
- `CVGenerator`: Only handles LLM analysis
- `PDFExporter`: Only handles PDF generation
- `app.py`: Only handles UI and workflow

## 📦 Key Classes & Functions

### app.py
```python
initialize_session_state()      # Setup Streamlit state
render_header()                  # Display app header
render_sidebar()                 # LLM configuration UI
render_upload_section()          # CV upload & JD input
render_ats_analysis()            # ATS score display
display_ats_results()            # Keyword analysis
render_cv_generator()            # Optimized CV review
render_pdf_export()              # PDF download
```

### cv_parser.py
```python
class CVParser:
    extract_from_pdf()           # PDF → text
    extract_from_docx()          # DOCX → text
    extract_text()               # Unified interface
```

### cv_generator.py
```python
class CVGenerator:
    __init__(provider, api_key, model)
    _get_system_prompt()         # Returns truthfulness rules
    analyze_cv(cv_text, jd)      # Full analysis
    get_ats_score(cv_text, jd)   # Score only
```

### llm_integrations.py
```python
class LLMProvider:               # Base class
    generate(system, user)       # Abstract method

class GeminiProvider(LLMProvider)
class OpenRouterProvider(LLMProvider)
class GroqProvider(LLMProvider)

class LLMManager:
    get_provider(name, key, model)
```

### pdf_exporter.py
```python
class PDFExporter:
    __init__()
    _setup_custom_styles()       # Professional formatting
    generate_pdf(cv_data, bullets)
```

## 🎨 UI Component Hierarchy

```
Streamlit App
├── Header (Title + Subtitle)
├── Sidebar
│   ├── Provider Selection (Dropdown)
│   ├── Model Name (Text Input)
│   └── API Key (Password Input)
├── Main Content
│   ├── Upload Section
│   │   ├── CV Upload (File Uploader)
│   │   └── Job Description (Text Area)
│   ├── ATS Analysis
│   │   ├── Run Analysis Button
│   │   ├── ATS Score Display
│   │   └── Keyword Breakdown (3 columns)
│   ├── CV Generator
│   │   ├── Profile Section
│   │   ├── Summary Comparison
│   │   ├── Skills Comparison
│   │   └── Work Experience
│   │       └── Expandable Job Sections
│   │           └── Checkboxes for Bullets
│   └── PDF Export
│       ├── Generate PDF Button
│       └── Download Button
└── Footer
```

## 🔄 State Management

### Streamlit Session State
```python
st.session_state = {
    'cv_text': str | None,              # Extracted CV text
    'job_description': str | None,      # User-input JD
    'analysis_result': dict | None,     # Full LLM response
    'selected_bullets': {               # Selected bullets per job
        'job_0': ['bullet_1', 'bullet_2'],
        'job_1': ['bullet_6', 'bullet_7'],
        ...
    }
}
```

## 📝 JSON Schema (LLM Response)

```json
{
  "analysis": {
    "ats_score": 0-100,
    "score_reasoning": "string",
    "keywords": {
      "matched_green": ["skill1", "skill2"],
      "missing_red": ["skill3", "skill4"],
      "irrelevant_blue": ["skill5"]
    }
  },
  "profile": {
    "name": "string",
    "contact_info": "string",
    "summary": {
      "original": "string",
      "optimized": "string"
    }
  },
  "technical_skills": {
    "original": ["skill1", "skill2"],
    "optimized": ["skill3", "skill1"]
  },
  "work_experience": [
    {
      "company": "string",
      "role": "string",
      "dates": "string",
      "bullets": [
        {
          "id": "unique_id",
          "original": "string | null",
          "optimized": "string",
          "is_new_suggestion": boolean,
          "change_reason": "string"
        }
      ]
    }
  ],
  "education": [{"details": "string"}],
  "certifications": [{"details": "string"}]
}
```

## 🧪 Testing Points

### Unit Testing Targets
1. `CVParser.extract_text()` - Various file formats
2. `LLMManager.get_provider()` - Provider selection
3. `PDFExporter.generate_pdf()` - PDF generation

### Integration Testing
1. Full CV analysis workflow
2. Bullet selection and PDF export
3. Error handling for invalid API keys

### Manual Testing
1. Upload different CV formats
2. Test with various JDs
3. Try different LLM providers
4. Verify truthfulness flags
5. Check PDF rendering

## 🚀 Deployment Options

### Local Development
```bash
streamlit run app.py
```

### Streamlit Cloud
1. Push to GitHub
2. Connect to Streamlit Cloud
3. Add API keys to secrets
4. Deploy

### Docker
```dockerfile
FROM python:3.9
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["streamlit", "run", "app.py"]
```

## 📊 Performance Metrics

| Component | Size | Lines | Dependencies |
|-----------|------|-------|--------------|
| app.py | 15KB | ~450 | streamlit, all modules |
| cv_generator.py | 5.7KB | ~120 | llm_integrations |
| llm_integrations.py | 5.5KB | ~140 | 3 LLM SDKs |
| pdf_exporter.py | 6.9KB | ~180 | reportlab |
| cv_parser.py | 1.6KB | ~50 | PyPDF2, docx |
| **Total** | **~35KB** | **~940** | 9 packages |

## 🔐 Security Checklist

- [x] API keys in password fields
- [x] .gitignore includes .env
- [x] No hardcoded credentials
- [x] In-memory processing only
- [x] No external logging
- [x] HTTPS for API calls (enforced by SDKs)

---

**Project designed for maintainability, extensibility, and professional production use.**
