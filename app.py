"""
Professional CV Maker - Main Streamlit Application
ATS-Optimized Resume Generator for US Market
"""
import streamlit as st
from cv_parser import CVParser
from cv_generator import CVGenerator
from pdf_exporter import PDFExporter
from typing import Dict, List
import traceback
import os
from pathlib import Path
from dotenv import load_dotenv, set_key

# Load environment variables from .env file
ENV_FILE = Path(__file__).parent / '.env'
load_dotenv(ENV_FILE)


def save_api_key(provider: str, api_key: str):
    """Save API key to .env file"""
    if api_key:
        key_name = f"{provider.upper()}_API_KEY"
        # Create .env file if it doesn't exist
        if not ENV_FILE.exists():
            ENV_FILE.touch()
        set_key(str(ENV_FILE), key_name, api_key)


def load_api_key(provider: str) -> str:
    """Load API key from .env file"""
    key_name = f"{provider.upper()}_API_KEY"
    return os.getenv(key_name, "")


def save_model(provider: str, model: str):
    """Save model name to .env file"""
    if model:
        key_name = f"{provider.upper()}_MODEL"
        # Create .env file if it doesn't exist
        if not ENV_FILE.exists():
            ENV_FILE.touch()
        set_key(str(ENV_FILE), key_name, model)


def load_model(provider: str, default: str) -> str:
    """Load model name from .env file"""
    key_name = f"{provider.upper()}_MODEL"
    return os.getenv(key_name, default)


# Page configuration
st.set_page_config(
    page_title="Professional CV Maker - ATS Optimizer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2c5aa0;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .keyword-green {
        background-color: #d4edda;
        color: #155724;
        padding: 5px 10px;
        border-radius: 5px;
        margin: 3px;
        display: inline-block;
    }
    .keyword-red {
        background-color: #f8d7da;
        color: #721c24;
        padding: 5px 10px;
        border-radius: 5px;
        margin: 3px;
        display: inline-block;
    }
    .keyword-blue {
        background-color: #d1ecf1;
        color: #0c5460;
        padding: 5px 10px;
        border-radius: 5px;
        margin: 3px;
        display: inline-block;
    }
    .ats-score {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
    }
    .bullet-new {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 10px;
        margin: 5px 0;
    }
    .bullet-optimized {
        background-color: #f8f9fa;
        border-left: 4px solid #28a745;
        padding: 10px;
        margin: 5px 0;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'cv_text' not in st.session_state:
        st.session_state.cv_text = None
    if 'job_description' not in st.session_state:
        st.session_state.job_description = None
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None
    if 'selected_bullets' not in st.session_state:
        st.session_state.selected_bullets = {}


def render_header():
    """Render application header"""
    st.markdown('<div class="main-header">📄 Professional CV Maker</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">ATS-Optimized Resume Generator for US Market</div>', unsafe_allow_html=True)


def render_sidebar() -> Dict:
    """Render sidebar with LLM configuration"""
    st.sidebar.title("⚙️ LLM Configuration")

    # Provider selection
    provider = st.sidebar.selectbox(
        "Select LLM Provider",
        ["Gemini", "OpenRouter", "Groq"],
        help="Choose your preferred LLM provider"
    )

    st.sidebar.markdown("---")
    
    # Load saved API key and model for the selected provider
    saved_api_key = load_api_key(provider)

    # Default models for each provider
    default_models = {
        "Gemini": "gemini-1.5-flash",
        "OpenRouter": "anthropic/claude-3.5-sonnet",
        "Groq": "llama-3.3-70b-versatile"
    }
    saved_model = load_model(provider, default_models[provider])

    # Configuration based on provider
    if provider == "Gemini":
        st.sidebar.subheader("🤖 Gemini Configuration")
        model = st.sidebar.text_input(
            "Model Name",
            value=saved_model,
            help="e.g., gemini-1.5-flash, gemini-1.5-pro"
        )
        api_key = st.sidebar.text_input(
            "API Key",
            value=saved_api_key,
            type="password",
            help="Your Google AI Studio API key"
        )

    elif provider == "OpenRouter":
        st.sidebar.subheader("🔀 OpenRouter Configuration")
        model = st.sidebar.text_input(
            "Model Name",
            value=saved_model,
            help="e.g., anthropic/claude-3.5-sonnet, openai/gpt-4"
        )
        api_key = st.sidebar.text_input(
            "API Key",
            value=saved_api_key,
            type="password",
            help="Your OpenRouter API key"
        )

    elif provider == "Groq":
        st.sidebar.subheader("⚡ Groq Configuration")
        model = st.sidebar.text_input(
            "Model Name",
            value=saved_model,
            help="e.g., llama-3.3-70b-versatile, mixtral-8x7b-32768"
        )
        api_key = st.sidebar.text_input(
            "API Key",
            value=saved_api_key,
            type="password",
            help="Your Groq API key"
        )
    
    # Save settings button
    if api_key or model:
        if st.sidebar.button("💾 Save Settings", help="Save API key and model for future sessions"):
            if api_key:
                save_api_key(provider, api_key)
            if model:
                save_model(provider, model)
            st.sidebar.success(f"✅ {provider} settings saved!")
    
    # Show status of saved settings
    settings_loaded = []
    if saved_api_key:
        settings_loaded.append("API key")
    if saved_model != default_models[provider]:
        settings_loaded.append("model")
    if settings_loaded:
        st.sidebar.caption(f"🔑 {', '.join(settings_loaded)} loaded from saved settings")

    return {
        "provider": provider.lower(),
        "model": model,
        "api_key": api_key
    }


def render_upload_section():
    """Render CV upload and job description input section"""
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📤 Upload Your CV")
        uploaded_file = st.file_uploader(
            "Upload CV (PDF or DOC/DOCX)",
            type=['pdf', 'doc', 'docx'],
            help="Upload your current resume"
        )

        if uploaded_file:
            try:
                with st.spinner("Extracting text from CV..."):
                    cv_text = CVParser.extract_text(uploaded_file, uploaded_file.name)
                    st.session_state.cv_text = cv_text
                st.success(f"✅ CV uploaded successfully! ({len(cv_text)} characters)")

                with st.expander("📄 View Extracted CV Text"):
                    st.text_area("CV Content", cv_text, height=200, disabled=True)
            except Exception as e:
                st.error(f"❌ Error reading CV: {str(e)}")

    with col2:
        st.subheader("📋 Job Description")
        job_description = st.text_area(
            "Paste the target job description here",
            height=300,
            help="Paste the complete job description you're applying for"
        )

        if job_description:
            st.session_state.job_description = job_description
            st.success(f"✅ Job description entered! ({len(job_description)} characters)")


def render_ats_analysis(config: Dict):
    """Render ATS analysis section"""
    st.markdown("---")
    st.subheader("🎯 Step 1: ATS Analysis")

    if not st.session_state.cv_text or not st.session_state.job_description:
        st.warning("⚠️ Please upload a CV and enter a job description first.")
        return

    if not config['api_key']:
        st.warning("⚠️ Please configure your LLM API key in the sidebar.")
        return

    if st.button("🔍 Run ATS Analysis", type="primary", use_container_width=True):
        try:
            with st.spinner("Analyzing CV with ATS system..."):
                generator = CVGenerator(
                    config['provider'],
                    config['api_key'],
                    config['model']
                )

                result = generator.analyze_cv(
                    st.session_state.cv_text,
                    st.session_state.job_description
                )

                st.session_state.analysis_result = result

        except Exception as e:
            st.error(f"❌ Error during analysis: {str(e)}")
            st.code(traceback.format_exc())
            return

    # Display results if available
    if st.session_state.analysis_result:
        display_ats_results(st.session_state.analysis_result)


def display_ats_results(result: Dict):
    """Display ATS analysis results"""
    analysis = result.get('analysis', {})

    # ATS Score
    st.markdown("### 📊 ATS Score")
    ats_score = analysis.get('ats_score', 0)

    col1, col2 = st.columns([1, 2])
    with col1:
        # Color code based on score
        if ats_score >= 80:
            color = "#28a745"
        elif ats_score >= 60:
            color = "#ffc107"
        else:
            color = "#dc3545"

        st.markdown(
            f'<div class="ats-score" style="color: {color};">{ats_score}%</div>',
            unsafe_allow_html=True
        )

    with col2:
        st.info(analysis.get('score_reasoning', ''))

    st.markdown("---")

    # Keyword Analysis
    st.markdown("### 🔑 Keyword Analysis")

    keywords = analysis.get('keywords', {})

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**✅ Matched Keywords (Green)**")
        matched = keywords.get('matched_green', [])
        if matched:
            for kw in matched:
                st.markdown(f'<span class="keyword-green">{kw}</span>', unsafe_allow_html=True)
        else:
            st.write("None")

    with col2:
        st.markdown("**❌ Missing Keywords (Red)**")
        missing = keywords.get('missing_red', [])
        if missing:
            for kw in missing:
                st.markdown(f'<span class="keyword-red">{kw}</span>', unsafe_allow_html=True)
        else:
            st.write("None")

    with col3:
        st.markdown("**ℹ️ Irrelevant Keywords (Blue)**")
        irrelevant = keywords.get('irrelevant_blue', [])
        if irrelevant:
            for kw in irrelevant:
                st.markdown(f'<span class="keyword-blue">{kw}</span>', unsafe_allow_html=True)
        else:
            st.write("None")


def render_cv_generator():
    """Render optimized CV generation section"""
    st.markdown("---")
    st.subheader("✨ Step 2: Generate Optimized CV")

    if not st.session_state.analysis_result:
        st.warning("⚠️ Please run ATS analysis first.")
        return

    result = st.session_state.analysis_result

    # Display optimized profile
    st.markdown("### 👤 Profile")
    profile = result.get('profile', {})
    st.markdown(f"**Name:** {profile.get('name', 'N/A')}")
    
    # Format contact info for display
    contact = profile.get('contact_info', {})
    if isinstance(contact, dict):
        contact_parts = []
        if contact.get('phone'):
            contact_parts.append(contact['phone'])
        if contact.get('email'):
            contact_parts.append(contact['email'])
        if contact.get('linkedin'):
            contact_parts.append(f"[LinkedIn]({contact['linkedin']})")
        if contact.get('location'):
            contact_parts.append(contact['location'])
        contact_display = ' | '.join(contact_parts)
    else:
        contact_display = contact if contact else 'N/A'
    st.markdown(f"**Contact:** {contact_display}")

    # Summary comparison
    st.markdown("### 📝 Professional Summary")
    summary = profile.get('summary', {})

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Original**")
        st.text_area("orig_summary", summary.get('original', ''), height=150, disabled=True, label_visibility="collapsed")
    with col2:
        st.markdown("**Optimized**")
        st.text_area("opt_summary", summary.get('optimized', ''), height=150, disabled=True, label_visibility="collapsed")

    # Technical Skills
    st.markdown("### 💻 Technical Skills")
    tech_skills = result.get('technical_skills', {})

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Original**")
        st.write(", ".join(tech_skills.get('original', [])))
    with col2:
        st.markdown("**Optimized (Prioritized)**")
        st.write(", ".join(tech_skills.get('optimized', [])))

    # Work Experience with bullet selection
    st.markdown("### 💼 Work Experience")
    st.markdown("**Review and select bullets to include in your optimized CV:**")

    work_exp = result.get('work_experience', [])

    for idx, job in enumerate(work_exp):
        job_key = f"job_{idx}"

        with st.expander(f"**{job.get('role', 'Role')}** at {job.get('company', 'Company')} ({job.get('dates', '')})", expanded=True):

            if job_key not in st.session_state.selected_bullets:
                # Pre-select non-new suggestions by default
                st.session_state.selected_bullets[job_key] = [
                    bullet['id'] for bullet in job.get('bullets', [])
                    if not bullet.get('is_new_suggestion', False)
                ]

            for bullet in job.get('bullets', []):
                bullet_id = bullet['id']
                is_new = bullet.get('is_new_suggestion', False)

                # Display bullet with styling
                if is_new:
                    st.markdown(f'<div class="bullet-new">', unsafe_allow_html=True)
                    st.markdown(f"**⚠️ NEW SUGGESTION** (Review carefully - verify truthfulness)")
                else:
                    st.markdown(f'<div class="bullet-optimized">', unsafe_allow_html=True)

                # Checkbox for selection
                is_selected = bullet_id in st.session_state.selected_bullets.get(job_key, [])

                selected = st.checkbox(
                    f"{bullet['optimized']}",
                    value=is_selected,
                    key=f"{job_key}_{bullet_id}",
                    help=bullet.get('change_reason', '')
                )

                # Update selection
                if selected and bullet_id not in st.session_state.selected_bullets.get(job_key, []):
                    if job_key not in st.session_state.selected_bullets:
                        st.session_state.selected_bullets[job_key] = []
                    st.session_state.selected_bullets[job_key].append(bullet_id)
                elif not selected and bullet_id in st.session_state.selected_bullets.get(job_key, []):
                    st.session_state.selected_bullets[job_key].remove(bullet_id)

                # Show original if exists
                if bullet.get('original'):
                    with st.expander("📄 View Original"):
                        st.write(bullet['original'])

                st.markdown(f"**Reason:** {bullet.get('change_reason', '')}")
                st.markdown('</div>', unsafe_allow_html=True)

    # Education and Certifications
    st.markdown("### 🎓 Education")
    for edu in result.get('education', []):
        st.write(f"• {edu.get('details', '')}")

    st.markdown("### 🏆 Certifications")
    certs = result.get('certifications', [])
    if certs:
        for cert in certs:
            st.write(f"• {cert.get('details', '')}")
    else:
        st.write("No certifications listed")


def build_optimized_cv_text(analysis_result: Dict, selected_bullets: Dict) -> str:
    """Build plain text version of optimized CV for re-evaluation"""
    lines = []
    
    # Profile
    profile = analysis_result.get('profile', {})
    lines.append(profile.get('name', ''))
    
    # Format contact info
    contact = profile.get('contact_info', {})
    if isinstance(contact, dict):
        contact_parts = []
        if contact.get('phone'):
            contact_parts.append(contact['phone'])
        if contact.get('email'):
            contact_parts.append(contact['email'])
        if contact.get('linkedin'):
            contact_parts.append(contact['linkedin'])
        if contact.get('location'):
            contact_parts.append(contact['location'])
        lines.append(' | '.join(contact_parts))
    else:
        lines.append(contact if contact else '')
    lines.append('')
    
    # Summary
    summary = profile.get('summary', {})
    summary_text = summary.get('optimized', '') if isinstance(summary, dict) else summary
    if summary_text:
        lines.append('PROFESSIONAL SUMMARY')
        lines.append(summary_text)
        lines.append('')
    
    # Technical Skills
    tech_skills = analysis_result.get('technical_skills', {})
    optimized_skills = tech_skills.get('optimized', [])
    if optimized_skills:
        lines.append('TECHNICAL SKILLS')
        lines.append(', '.join(optimized_skills))
        lines.append('')
    
    # Work Experience
    work_exp = analysis_result.get('work_experience', [])
    if work_exp:
        lines.append('WORK EXPERIENCE')
        for idx, job in enumerate(work_exp):
            job_key = f"job_{idx}"
            lines.append(f"{job.get('role', '')} | {job.get('company', '')} | {job.get('dates', '')}")
            
            selected_ids = selected_bullets.get(job_key, [])
            for bullet in job.get('bullets', []):
                if bullet['id'] in selected_ids:
                    lines.append(f"• {bullet['optimized']}")
            lines.append('')
    
    # Education
    education = analysis_result.get('education', [])
    if education:
        lines.append('EDUCATION')
        for edu in education:
            lines.append(edu.get('details', ''))
        lines.append('')
    
    # Certifications
    certs = analysis_result.get('certifications', [])
    if certs:
        lines.append('CERTIFICATIONS')
        for cert in certs:
            lines.append(cert.get('details', ''))
    
    return '\n'.join(lines)


def render_pdf_export():
    """Render document export section with PDF and Word options"""
    st.markdown("---")
    st.subheader("📥 Step 3: Download Optimized CV")

    if not st.session_state.analysis_result:
        st.warning("⚠️ Please run ATS analysis and generate CV first.")
        return

    st.info("📄 Your CV will be automatically optimized to fit within **2 pages maximum** for ATS compatibility.")
    
    # Format selection
    format_choice = st.radio(
        "Select download format:",
        ["PDF", "Word (.docx)"],
        horizontal=True,
        help="Choose your preferred format. PDF is recommended for ATS systems."
    )

    if st.button("📄 Generate Resume", type="primary", use_container_width=True):
        try:
            with st.spinner("Generating professional resume..."):
                exporter = PDFExporter()
                profile = st.session_state.analysis_result.get('profile', {})
                base_filename = profile.get('name', 'Resume').replace(' ', '_')
                
                if format_choice == "PDF":
                    # Generate PDF
                    pdf_buffer = exporter.generate_pdf(
                        st.session_state.analysis_result,
                        st.session_state.selected_bullets
                    )
                    filename = f"{base_filename}_Optimized.pdf"
                    
                    st.download_button(
                        label="⬇️ Download Optimized Resume (PDF)",
                        data=pdf_buffer,
                        file_name=filename,
                        mime="application/pdf",
                        use_container_width=True
                    )
                else:
                    # Generate Word document
                    word_buffer = exporter.generate_word(
                        st.session_state.analysis_result,
                        st.session_state.selected_bullets
                    )
                    filename = f"{base_filename}_Optimized.docx"
                    
                    st.download_button(
                        label="⬇️ Download Optimized Resume (Word)",
                        data=word_buffer,
                        file_name=filename,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )

                st.success(f"✅ {format_choice} generated successfully! Click the button above to download.")

        except Exception as e:
            st.error(f"❌ Error generating document: {str(e)}")
            st.code(traceback.format_exc())


def render_ats_re_evaluation(config: Dict):
    """Render ATS re-evaluation section to compare before/after scores"""
    st.markdown("---")
    st.subheader("📊 Step 4: Re-Evaluate ATS Score")

    if not st.session_state.analysis_result:
        st.warning("⚠️ Please complete the previous steps first.")
        return

    if not st.session_state.job_description:
        st.warning("⚠️ Job description is required for re-evaluation.")
        return

    st.info("🔄 Re-evaluate your optimized CV to see how the ATS score has improved after optimization.")

    if st.button("🔄 Re-Evaluate Optimized CV", type="secondary", use_container_width=True):
        try:
            with st.spinner("Re-evaluating optimized CV against job description..."):
                # Build the optimized CV text
                optimized_cv_text = build_optimized_cv_text(
                    st.session_state.analysis_result,
                    st.session_state.selected_bullets
                )

                # Get the re-evaluation
                generator = CVGenerator(
                    config['provider'],
                    config['api_key'],
                    config['model']
                )

                re_eval_result = generator.re_evaluate_optimized_cv(
                    optimized_cv_text,
                    st.session_state.job_description
                )

                # Get original score
                original_score = st.session_state.analysis_result.get('analysis', {}).get('ats_score', 0)
                new_score = re_eval_result.get('ats_score', 0)
                score_diff = new_score - original_score

                # Display comparison
                st.markdown("### 📈 ATS Score Comparison")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown("**Original Score**")
                    orig_color = "#dc3545" if original_score < 60 else "#ffc107" if original_score < 80 else "#28a745"
                    st.markdown(
                        f'<div style="font-size: 2.5rem; font-weight: bold; color: {orig_color}; text-align: center;">{original_score}%</div>',
                        unsafe_allow_html=True
                    )
                
                with col2:
                    st.markdown("**Optimized Score**")
                    new_color = "#dc3545" if new_score < 60 else "#ffc107" if new_score < 80 else "#28a745"
                    st.markdown(
                        f'<div style="font-size: 2.5rem; font-weight: bold; color: {new_color}; text-align: center;">{new_score}%</div>',
                        unsafe_allow_html=True
                    )
                
                with col3:
                    st.markdown("**Improvement**")
                    if score_diff > 0:
                        diff_color = "#28a745"
                        diff_icon = "📈"
                        diff_text = f"+{score_diff}%"
                    elif score_diff < 0:
                        diff_color = "#dc3545"
                        diff_icon = "📉"
                        diff_text = f"{score_diff}%"
                    else:
                        diff_color = "#6c757d"
                        diff_icon = "➡️"
                        diff_text = "0%"
                    
                    st.markdown(
                        f'<div style="font-size: 2.5rem; font-weight: bold; color: {diff_color}; text-align: center;">{diff_icon} {diff_text}</div>',
                        unsafe_allow_html=True
                    )

                # Score reasoning
                st.markdown("### 💡 Score Analysis")
                st.info(re_eval_result.get('score_reasoning', 'No reasoning provided.'))

                # Keyword analysis
                keywords = re_eval_result.get('keywords', {})
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**✅ Matched Keywords**")
                    matched = keywords.get('matched_green', [])
                    if matched:
                        for kw in matched:
                            st.markdown(f'<span class="keyword-green">{kw}</span>', unsafe_allow_html=True)
                    else:
                        st.write("None")
                
                with col2:
                    st.markdown("**❌ Still Missing**")
                    missing = keywords.get('missing_red', [])
                    if missing:
                        for kw in missing:
                            st.markdown(f'<span class="keyword-red">{kw}</span>', unsafe_allow_html=True)
                    else:
                        st.success("All critical keywords covered! 🎉")

                # Improvement notes
                improvement_notes = keywords.get('improvement_notes', '')
                if improvement_notes:
                    st.markdown("### 📝 Improvement Notes")
                    st.success(improvement_notes)

                # Final verdict
                st.markdown("### 🏆 Final Verdict")
                if new_score >= 80:
                    st.success(f"🎉 Excellent! Your optimized CV scores {new_score}% - highly competitive for ATS systems!")
                elif new_score >= 60:
                    st.warning(f"⚠️ Good progress! Your CV scores {new_score}%. Consider adding more missing keywords to improve further.")
                else:
                    st.error(f"❌ Your CV scores {new_score}%. Review the missing keywords and consider including relevant experience.")

        except Exception as e:
            st.error(f"❌ Error during re-evaluation: {str(e)}")
            st.code(traceback.format_exc())


def main():
    """Main application function"""
    initialize_session_state()
    render_header()

    # Sidebar configuration
    config = render_sidebar()

    # Main content
    render_upload_section()
    render_ats_analysis(config)
    render_cv_generator()
    render_pdf_export()
    render_ats_re_evaluation(config)

    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666;'>"
        "Professional CV Maker - ATS-Optimized Resume Generator | "
        "Built with Streamlit, Gemini, OpenRouter & Groq"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
