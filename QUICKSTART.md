# Quick Start Guide

## 5-Minute Setup

### Step 1: Install Dependencies

**Mac/Linux:**
```bash
chmod +x install.sh
./install.sh
```

**Windows:**
```cmd
install.bat
```

**Manual Installation:**
```bash
pip install -r requirements.txt
```

### Step 2: Get an API Key (Free)

Choose ONE provider:

#### Option A: Gemini (Recommended for beginners)
1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key

#### Option B: OpenRouter
1. Go to https://openrouter.ai/
2. Sign up and get API key
3. Add credits ($5 minimum)

#### Option C: Groq (Fastest)
1. Go to https://console.groq.com/
2. Sign up and create API key
3. Free tier available

### Step 3: Run the Application

```bash
streamlit run app.py
```

Opens automatically at http://localhost:8501

### Step 4: Configure in Sidebar

1. Select your LLM provider (e.g., "Gemini")
2. Enter model name (default: `gemini-1.5-flash`)
3. Paste your API key
4. Click outside the field to save

### Step 5: Upload and Analyze

1. **Upload CV**: Drop your PDF or DOCX in the left column
2. **Paste Job Description**: Copy-paste the full JD in the right column
3. **Click "Run ATS Analysis"**: Wait 10-30 seconds
4. **Review Results**:
   - Check your ATS score
   - Review keyword matches (Green/Red/Blue)
5. **Select Bullets**: Check/uncheck bullets you want in the final CV
6. **Download PDF**: Click "Generate PDF Resume"

## Example Workflow

```
1. Upload: MyResume.pdf
2. Paste: Senior Software Engineer JD from Google
3. API: Gemini + gemini-1.5-flash
4. Analyze → 67% ATS Score
5. Review: 12 red keywords (missing), 23 green (matched)
6. Select: 18/22 suggested bullets (verify 4 new suggestions)
7. Download: MyResume_Optimized.pdf
```

## Common First-Time Issues

### "Module not found"
```bash
pip install -r requirements.txt
```

### "Invalid API key"
- Copy-paste again (no extra spaces)
- Verify key is active in provider console
- Try regenerating the key

### "JSON parsing error"
- Switch to a different model
- Try: `gemini-1.5-flash` or `anthropic/claude-3.5-sonnet`

### PDF too long
- Deselect some bullet points
- Focus on most recent 2-3 jobs
- Aim for 1-2 pages

## Tips for Best Results

1. **Upload a Complete CV**: Include all jobs, even brief ones
2. **Full Job Description**: Copy everything, including "nice to have" skills
3. **Review Red Bullets**: New suggestions marked in red - verify they're truthful!
4. **Iterate**: Run multiple times with different JDs
5. **Save Versions**: Download different optimized versions for different roles

## Cost Estimate

- **Gemini Flash**: ~$0.01-0.05 per CV
- **Groq**: Free tier available
- **OpenRouter (GPT-4)**: ~$0.50-1.00 per CV

## Next Steps

- Read full [README.md](README.md) for advanced features
- Try different models to compare quality
- Experiment with bullet selection for page length
- Save API keys securely (don't commit to git!)

---

**Need Help?** Check README.md Troubleshooting section
