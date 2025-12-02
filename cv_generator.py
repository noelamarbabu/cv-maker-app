"""
CV Generator Module - Main logic for ATS analysis and CV optimization
"""
from typing import Dict, Optional
from llm_integrations import LLMManager


class CVGenerator:
    """Handles CV analysis and optimization using LLM"""

    def __init__(self, provider_name: str, api_key: str, model: str):
        """
        Initialize CV Generator with LLM provider

        Args:
            provider_name: Name of LLM provider (gemini, openrouter, groq)
            api_key: API key for the provider
            model: Model name to use
        """
        self.llm_provider = LLMManager.get_provider(provider_name, api_key, model)
        self.system_prompt = self._get_system_prompt()

    def _get_system_prompt(self) -> str:
        """Get the system prompt for CV optimization"""
        return """### SYSTEM ROLE & OBJECTIVE
You are an expert Senior Technical Recruiter and ATS (Applicant Tracking System) Optimization Engine. Your goal is to analyze a Candidate's CV and a target Job Description (JD) to produce a structured JSON object that optimizes the resume for maximum ATS scoring while strictly adhering to factual truth.

### RULES & CONSTRAINTS (CRITICAL)
1.  **Truthfulness (The "Essence" Rule):**
    *   NEVER invent companies, job titles, dates of employment, or educational degrees.
    *   NEVER invent numerical metrics (e.g., do not add "improved by 50%" if no number existed). Use qualitative improvements if numbers are absent.
2.  **Keyword Integration:**
    *   Identify high-value keywords in the JD (Skills, Tools, Methodologies).
    *   Rewrite existing bullet points to include these keywords naturally.
3.  **Handling Missing Skills ( The "Red" Logic):**
    *   If a critical hard skill (e.g., "Kafka", "Kubernetes") appears in the JD but is TOTALLY ABSENT from the CV:
    *   Create a **new** bullet point suggestion that incorporates this skill into the most relevant past job role.
    *   **CRITICAL:** You MUST flag this specific bullet object with `"is_new_suggestion": true`.
4.  **Handling Existing Skills (The "Yellow" Logic):**
    *   If a bullet point exists but is weak, rewrite it using "Power Verbs" (e.g., Engineered, Orchestrated, Deployed) and JD keywords.
    *   Flag this with `"is_new_suggestion": false`.
5.  **Output Format:**
    *   Return **ONLY** valid JSON. Do not include markdown formatting (like ```json).

### JSON OUTPUT SCHEMA
You must follow this structure exactly:

{
  "analysis": {
    "ats_score": "Integer 0-100",
    "score_reasoning": "Brief explanation of the score.",
    "keywords": {
      "matched_green": ["List of skills present in BOTH CV and JD"],
      "missing_red": ["List of critical skills in JD but MISSING in CV"],
      "irrelevant_blue": ["List of valid IT skills in CV but NOT in JD (do not remove them, just list here)"]
    }
  },
  "profile": {
    "name": "Candidate Name",
    "contact_info": {
      "phone": "Phone number or null if not found",
      "email": "Email address or null if not found",
      "linkedin": "Full LinkedIn URL (e.g., https://linkedin.com/in/username) or null if not found",
      "location": "City, State or null if not found"
    },
    "summary": {
      "original": "The full original summary text...",
      "optimized": "Rewritten summary integrating top 3-5 missing keywords and emphasizing relevant experience..."
    }
  },
  "technical_skills": {
    "original": ["Original", "List"],
    "optimized": ["Reordered", "List", "Prioritizing", "JD", "Keywords"]
  },
  "work_experience": [
    {
      "company": "Company Name",
      "role": "Job Title",
      "dates": "Date Range",
      "bullets": [
        {
          "id": "Unique_ID_1",
          "original": "The original bullet text (or null if this is a new suggestion)",
          "optimized": "The optimized bullet text...",
          "is_new_suggestion": false,
          "change_reason": "Explanation (e.g., 'Added context for Azure Data Factory to match JD')."
        },
        {
          "id": "Unique_ID_2",
          "original": null,
          "optimized": "Designed and deployed event-streaming architecture using Apache Kafka... (Example)",
          "is_new_suggestion": true,
          "change_reason": "JD requires Kafka. Suggested adding this if candidate possesses the skill."
        }
      ]
    }
  ],
  "education": [
    { "details": "Degree, University, Date" }
  ],
  "certifications": [
    { "details": "Name of certification" }
  ]
}"""

    def analyze_cv(self, cv_text: str, job_description: str) -> Dict:
        """
        Analyze CV against job description and generate optimized version

        Args:
            cv_text: Extracted text from CV
            job_description: Target job description

        Returns:
            Dictionary containing analysis and optimized CV data
        """
        user_prompt = f"""**Candidate CV:**
{cv_text}

**Job Description:**
{job_description}

Analyze the CV against this job description and provide the complete JSON output following the schema exactly."""

        try:
            result = self.llm_provider.generate(self.system_prompt, user_prompt)
            return result
        except Exception as e:
            raise Exception(f"Error during CV analysis: {str(e)}")

    def get_ats_score(self, cv_text: str, job_description: str) -> Dict:
        """
        Get ATS score and keyword analysis only (faster operation)

        Args:
            cv_text: Extracted text from CV
            job_description: Target job description

        Returns:
            Dictionary containing ATS score and keyword analysis
        """
        analysis = self.analyze_cv(cv_text, job_description)
        return {
            "ats_score": analysis.get("analysis", {}).get("ats_score", 0),
            "score_reasoning": analysis.get("analysis", {}).get("score_reasoning", ""),
            "keywords": analysis.get("analysis", {}).get("keywords", {})
        }

    def re_evaluate_optimized_cv(self, optimized_cv_text: str, job_description: str) -> Dict:
        """
        Re-evaluate the optimized CV to get a new ATS score

        Args:
            optimized_cv_text: The text content of the optimized CV
            job_description: Target job description

        Returns:
            Dictionary containing new ATS score and analysis
        """
        re_eval_prompt = """You are an ATS (Applicant Tracking System) scoring engine.
Analyze this optimized CV against the job description and provide ONLY the scoring analysis.

Return ONLY valid JSON in this exact format (no markdown):
{
  "ats_score": <Integer 0-100>,
  "score_reasoning": "<Brief explanation of the score>",
  "keywords": {
    "matched_green": ["List of skills present in BOTH CV and JD"],
    "missing_red": ["List of critical skills still MISSING"],
    "improvement_notes": "<What was improved from optimization>"
  }
}"""

        user_prompt = f"""**Optimized CV:**
{optimized_cv_text}

**Job Description:**
{job_description}

Analyze this optimized CV against the job description and provide the ATS score analysis."""

        try:
            result = self.llm_provider.generate(re_eval_prompt, user_prompt)
            return {
                "ats_score": result.get("ats_score", 0),
                "score_reasoning": result.get("score_reasoning", ""),
                "keywords": result.get("keywords", {})
            }
        except Exception as e:
            raise Exception(f"Error during re-evaluation: {str(e)}")
