"""
PDF Exporter Module - Generates professional PDF resume from optimized data
Classic Data Engineering Template - Times New Roman, High-Density Layout
Maintains 2-page maximum limit and supports Word export
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.colors import HexColor, black, blue
from reportlab.lib import colors
from io import BytesIO
from typing import Dict, List, Tuple
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Twips
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


class PDFExporter:
    """Generates professional PDF resume - Classic Data Engineering Template"""
    
    MAX_PAGES = 2

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_classic_styles()

    def _setup_classic_styles(self):
        """Setup Classic Data Engineering template styles - Times New Roman"""
        
        # Name style - 16-18pt, Bold, Uppercase, Centered
        self.styles.add(ParagraphStyle(
            name='CandidateName',
            parent=self.styles['Heading1'],
            fontSize=17,
            textColor=black,
            spaceBefore=0,
            spaceAfter=4,
            alignment=TA_CENTER,
            fontName='Times-Bold',
            leading=20
        ))

        # Contact info style - Single line, centered
        self.styles.add(ParagraphStyle(
            name='ContactInfo',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=black,
            alignment=TA_CENTER,
            spaceAfter=2,
            fontName='Times-Roman',
            leading=12
        ))
        
        # Target Role style - Bold, Title Case, Centered
        self.styles.add(ParagraphStyle(
            name='TargetRole',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=black,
            alignment=TA_CENTER,
            spaceBefore=2,
            spaceAfter=6,
            fontName='Times-Bold',
            leading=13
        ))

        # Section heading - 12-14pt, Bold, Left-aligned
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=12,
            textColor=black,
            spaceBefore=10,
            spaceAfter=2,
            fontName='Times-Bold',
            borderWidth=0,
            leading=14
        ))

        # Job header left (Role | Company | Location)
        self.styles.add(ParagraphStyle(
            name='JobHeaderLeft',
            parent=self.styles['Normal'],
            fontSize=10,
            fontName='Times-Bold',
            textColor=black,
            spaceAfter=1,
            leading=12
        ))

        # Job dates - Bold, right-aligned
        self.styles.add(ParagraphStyle(
            name='JobDates',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=black,
            spaceAfter=2,
            fontName='Times-Bold',
            alignment=TA_RIGHT,
            leading=12
        ))

        # Bullet points - 10-11pt, with support for inline bold
        self.styles.add(ParagraphStyle(
            name='BulletPoint',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=black,
            leftIndent=15,
            firstLineIndent=-15,
            spaceAfter=2,
            fontName='Times-Roman',
            leading=12,
            alignment=TA_JUSTIFY
        ))

        # Skills style - for category: items format
        self.styles.add(ParagraphStyle(
            name='SkillsItem',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=black,
            leftIndent=15,
            firstLineIndent=-15,
            spaceAfter=2,
            fontName='Times-Roman',
            leading=12
        ))
        
        # Summary/Body text - justified (renamed to avoid conflict with default BodyText)
        self.styles.add(ParagraphStyle(
            name='CVBodyText',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=black,
            spaceAfter=4,
            fontName='Times-Roman',
            leading=12,
            alignment=TA_JUSTIFY
        ))
        
        # Education line
        self.styles.add(ParagraphStyle(
            name='EducationLine',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=black,
            spaceAfter=2,
            fontName='Times-Roman',
            leading=12
        ))
        
        # Certification with hyperlink support
        self.styles.add(ParagraphStyle(
            name='CertificationItem',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=black,
            leftIndent=15,
            firstLineIndent=-15,
            spaceAfter=2,
            fontName='Times-Roman',
            leading=12
        ))

    def generate_pdf(self, cv_data: Dict, selected_bullets: Dict[str, List[str]]) -> BytesIO:
        """
        Generate PDF from optimized CV data with Classic Data Engineering template
        Maintains 2-page maximum limit

        Args:
            cv_data: Optimized CV data from LLM
            selected_bullets: Dict mapping job IDs to selected bullet IDs

        Returns:
            BytesIO containing PDF data
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.6*inch,
            leftMargin=0.6*inch,
            topMargin=0.5*inch,
            bottomMargin=0.5*inch
        )

        story = self._build_story(cv_data, selected_bullets)
        
        # Check page count and trim if necessary
        story = self._fit_to_max_pages(doc, story, cv_data, selected_bullets)

        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def _count_pages(self, doc: SimpleDocTemplate, story: List) -> int:
        """Count the number of pages the story would produce"""
        temp_buffer = BytesIO()
        temp_doc = SimpleDocTemplate(
            temp_buffer,
            pagesize=letter,
            rightMargin=0.6*inch,
            leftMargin=0.6*inch,
            topMargin=0.5*inch,
            bottomMargin=0.5*inch
        )
        
        # Build to count pages
        temp_doc.build(story[:])  # Use copy to avoid modifying original
        page_count = temp_doc.page
        return page_count
    
    def _fit_to_max_pages(self, doc: SimpleDocTemplate, story: List, 
                          cv_data: Dict, selected_bullets: Dict[str, List[str]]) -> List:
        """Trim content to fit within MAX_PAGES limit"""
        page_count = self._count_pages(doc, story)
        
        if page_count <= self.MAX_PAGES:
            return story
        
        # Strategy: Reduce bullets from work experience starting from oldest jobs
        work_exp = cv_data.get('work_experience', [])
        trimmed_bullets = {k: v[:] for k, v in selected_bullets.items()}  # Deep copy
        
        # Start trimming from the last (oldest) job
        for idx in range(len(work_exp) - 1, -1, -1):
            job_key = f"job_{idx}"
            if job_key in trimmed_bullets and len(trimmed_bullets[job_key]) > 2:
                # Keep at least 2 bullets per job
                while len(trimmed_bullets[job_key]) > 2:
                    trimmed_bullets[job_key].pop()
                    story = self._build_story(cv_data, trimmed_bullets)
                    page_count = self._count_pages(doc, story)
                    if page_count <= self.MAX_PAGES:
                        return story
        
        # If still too long, reduce to 1 bullet per job for older positions
        for idx in range(len(work_exp) - 1, 0, -1):  # Keep at least 2 for most recent
            job_key = f"job_{idx}"
            if job_key in trimmed_bullets and len(trimmed_bullets[job_key]) > 1:
                trimmed_bullets[job_key] = trimmed_bullets[job_key][:1]
                story = self._build_story(cv_data, trimmed_bullets)
                page_count = self._count_pages(doc, story)
                if page_count <= self.MAX_PAGES:
                    return story
        
        return story
    
    def _add_section_header(self, story: List, title: str):
        """Add a section header with full-width underline"""
        story.append(Paragraph(title.upper(), self.styles['SectionHeading']))
        story.append(HRFlowable(
            width="100%", 
            thickness=1.5, 
            color=black, 
            spaceBefore=0,
            spaceAfter=6
        ))
    
    def _make_contact_links_clickable(self, contact_str: str) -> str:
        """Convert email and LinkedIn URLs in contact string to clickable links"""
        import re
        
        # Make LinkedIn URLs clickable
        linkedin_pattern = r'(https?://(?:www\.)?linkedin\.com/in/[^\s|]+)'
        contact_str = re.sub(
            linkedin_pattern, 
            r'<a href="\1" color="blue"><u>\1</u></a>', 
            contact_str
        )
        
        # Make email addresses clickable
        email_pattern = r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
        contact_str = re.sub(
            email_pattern, 
            r'<a href="mailto:\1" color="blue">\1</a>', 
            contact_str
        )
        
        return contact_str
    
    def _build_story(self, cv_data: Dict, selected_bullets: Dict[str, List[str]]) -> List:
        """Build the story (content) for the PDF - Classic Data Engineering template"""
        story = []

        # ============ HEADER SECTION ============
        profile = cv_data.get('profile', {})
        
        # Line 1: Name in ALL CAPS and BOLD
        if profile.get('name'):
            name = profile['name'].upper()
            story.append(Paragraph(name, self.styles['CandidateName']))

        # Line 2: Contact info - Phone | Email | LinkedIn
        if profile.get('contact_info'):
            contact = profile['contact_info']
            # Handle structured contact info (dict) or string format
            if isinstance(contact, dict):
                contact_parts = []
                if contact.get('phone'):
                    contact_parts.append(contact['phone'])
                if contact.get('email'):
                    email = contact['email']
                    contact_parts.append(f'<a href="mailto:{email}" color="blue">{email}</a>')
                if contact.get('linkedin'):
                    linkedin = contact['linkedin']
                    # Extract display name from LinkedIn URL
                    linkedin_display = linkedin.replace('https://', '').replace('http://', '').replace('www.', '')
                    contact_parts.append(f'<a href="{linkedin}" color="blue"><u>{linkedin_display}</u></a>')
                if contact.get('location'):
                    contact_parts.append(contact['location'])
                contact_text = ' | '.join(contact_parts)
            else:
                # Legacy string format - try to make URLs clickable
                contact_text = self._make_contact_links_clickable(contact)
            story.append(Paragraph(contact_text, self.styles['ContactInfo']))
        
        # Line 3: Target Role (if available in summary or as separate field)
        target_role = profile.get('target_role', '')
        if not target_role:
            # Try to extract from summary or use a default
            summary_data = profile.get('summary', {})
            if isinstance(summary_data, dict):
                # Check if there's a role mentioned
                pass
        if target_role:
            story.append(Paragraph(target_role, self.styles['TargetRole']))
        
        # Thick horizontal line after header
        story.append(HRFlowable(
            width="100%", 
            thickness=2, 
            color=black, 
            spaceBefore=4,
            spaceAfter=8
        ))

        # ============ PROFESSIONAL SUMMARY ============
        summary = profile.get('summary', {})
        summary_text = summary.get('optimized', '') if isinstance(summary, dict) else summary
        if summary_text:
            self._add_section_header(story, 'Professional Summary')
            story.append(Paragraph(summary_text, self.styles['CVBodyText']))
            story.append(Spacer(1, 4))

        # ============ TECHNICAL SKILLS ============
        tech_skills = cv_data.get('technical_skills', {})
        skills_list = tech_skills.get('optimized', []) if isinstance(tech_skills, dict) else tech_skills
        
        if skills_list:
            self._add_section_header(story, 'Technical Skills')
            
            # Check if skills are categorized (dict format) or flat list
            if isinstance(skills_list, dict):
                # Categorized skills: {category: [skills]}
                for category, skills in skills_list.items():
                    if isinstance(skills, list):
                        skills_text = ', '.join(skills)
                    else:
                        skills_text = skills
                    bullet_text = f"• <b>{category}:</b> {skills_text}"
                    story.append(Paragraph(bullet_text, self.styles['SkillsItem']))
            elif isinstance(skills_list, list):
                # Try to detect if it's a list of category strings like "Cloud: AWS, GCP"
                for skill_item in skills_list:
                    if ':' in str(skill_item):
                        # Category format
                        parts = str(skill_item).split(':', 1)
                        bullet_text = f"• <b>{parts[0].strip()}:</b>{parts[1]}"
                    else:
                        bullet_text = f"• {skill_item}"
                    story.append(Paragraph(bullet_text, self.styles['SkillsItem']))
            
            story.append(Spacer(1, 4))

        # ============ WORK EXPERIENCE ============
        work_exp = cv_data.get('work_experience', [])
        if work_exp:
            self._add_section_header(story, 'Professional Experience')

            for idx, job in enumerate(work_exp):
                job_key = f"job_{idx}"
                
                # Job Header: Role | Company | Location    Date Range
                role = job.get('role', '')
                company = job.get('company', '')
                location = job.get('location', '')
                dates = job.get('dates', '')
                
                # Build the job header line with role/company on left, dates on right
                left_part = f"<b>{role}</b>"
                if company:
                    left_part += f" | <b>{company}</b>"
                if location:
                    left_part += f" | {location}"
                
                # Create a two-column layout for job header
                left_para = Paragraph(left_part, self.styles['JobHeaderLeft'])
                right_para = Paragraph(f"<b>{dates}</b>", self.styles['JobDates'])
                
                # Calculate available width
                page_width = letter[0] - 1.2*inch  # Account for margins
                
                job_header_table = Table(
                    [[left_para, right_para]],
                    colWidths=[page_width * 0.75, page_width * 0.25]
                )
                job_header_table.setStyle(TableStyle([
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
                    ('LEFTPADDING', (0, 0), (-1, -1), 0),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                    ('TOPPADDING', (0, 0), (-1, -1), 0),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
                ]))
                
                story.append(job_header_table)

                # Bullets with bold-impact formatting
                selected_bullet_ids = selected_bullets.get(job_key, [])
                for bullet in job.get('bullets', []):
                    if bullet['id'] in selected_bullet_ids:
                        bullet_text = bullet.get('optimized', '')
                        # The bullet text may contain <b></b> tags for bold formatting
                        # Ensure proper formatting
                        formatted_bullet = f"• {bullet_text}"
                        story.append(Paragraph(formatted_bullet, self.styles['BulletPoint']))

                story.append(Spacer(1, 6))

        # ============ EDUCATION ============
        education = cv_data.get('education', [])
        if education:
            self._add_section_header(story, 'Education')
            
            for edu in education:
                if isinstance(edu, dict):
                    # Structured education data
                    degree = edu.get('degree', '')
                    university = edu.get('university', edu.get('school', ''))
                    location = edu.get('location', '')
                    dates = edu.get('dates', edu.get('date', ''))
                    details = edu.get('details', '')
                    
                    if degree or university:
                        # Format: Degree | University | Location | Dates
                        parts = []
                        if degree:
                            parts.append(f"<b>{degree}</b>")
                        if university:
                            parts.append(university)
                        if location:
                            parts.append(location)
                        
                        left_text = ' | '.join(parts)
                        
                        if dates:
                            # Two-column layout
                            left_para = Paragraph(left_text, self.styles['EducationLine'])
                            right_para = Paragraph(f"<b>{dates}</b>", ParagraphStyle(
                                'EduDateRight',
                                parent=self.styles['EducationLine'],
                                alignment=TA_RIGHT
                            ))
                            
                            page_width = letter[0] - 1.2*inch
                            edu_table = Table(
                                [[left_para, right_para]],
                                colWidths=[page_width * 0.8, page_width * 0.2]
                            )
                            edu_table.setStyle(TableStyle([
                                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                                ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
                                ('LEFTPADDING', (0, 0), (-1, -1), 0),
                                ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                                ('TOPPADDING', (0, 0), (-1, -1), 0),
                                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
                            ]))
                            story.append(edu_table)
                        else:
                            story.append(Paragraph(left_text, self.styles['EducationLine']))
                    elif details:
                        story.append(Paragraph(details, self.styles['EducationLine']))
                else:
                    # Simple string format
                    story.append(Paragraph(str(edu.get('details', edu)), self.styles['EducationLine']))
            
            story.append(Spacer(1, 4))

        # ============ CERTIFICATIONS ============
        certifications = cv_data.get('certifications', [])
        if certifications:
            self._add_section_header(story, 'Certifications')
            
            for cert in certifications:
                if isinstance(cert, dict):
                    cert_text = cert.get('details', cert.get('name', ''))
                    cert_url = cert.get('url', '')
                    
                    if cert_url:
                        # Make it a clickable blue link
                        formatted_cert = f'• <a href="{cert_url}" color="blue"><u>{cert_text}</u></a>'
                    else:
                        formatted_cert = f"• {cert_text}"
                else:
                    formatted_cert = f"• {cert}"
                
                story.append(Paragraph(formatted_cert, self.styles['CertificationItem']))

        return story

    def generate_word(self, cv_data: Dict, selected_bullets: Dict[str, List[str]]) -> BytesIO:
        """
        Generate Word document from optimized CV data - Classic Data Engineering template

        Args:
            cv_data: Optimized CV data from LLM
            selected_bullets: Dict mapping job IDs to selected bullet IDs

        Returns:
            BytesIO containing Word document data
        """
        doc = Document()
        
        # Set up document margins (0.6 inch like PDF)
        for section in doc.sections:
            section.top_margin = Inches(0.5)
            section.bottom_margin = Inches(0.5)
            section.left_margin = Inches(0.6)
            section.right_margin = Inches(0.6)
        
        # ============ HEADER SECTION ============
        profile = cv_data.get('profile', {})
        
        # Line 1: Name in ALL CAPS and BOLD
        if profile.get('name'):
            name_para = doc.add_paragraph()
            name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            name_para.paragraph_format.space_after = Pt(4)
            name_run = name_para.add_run(profile['name'].upper())
            name_run.bold = True
            name_run.font.size = Pt(17)
            name_run.font.name = 'Times New Roman'
            name_run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')

        # Line 2: Contact info
        if profile.get('contact_info'):
            contact = profile['contact_info']
            contact_para = doc.add_paragraph()
            contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            contact_para.paragraph_format.space_after = Pt(2)
            
            # Handle structured contact info (dict) or string format
            if isinstance(contact, dict):
                contact_parts = []
                if contact.get('phone'):
                    contact_parts.append(('text', contact['phone']))
                if contact.get('email'):
                    contact_parts.append(('email', contact['email']))
                if contact.get('linkedin'):
                    contact_parts.append(('linkedin', contact['linkedin']))
                if contact.get('location'):
                    contact_parts.append(('text', contact['location']))
                
                for i, (part_type, part_value) in enumerate(contact_parts):
                    if i > 0:
                        sep_run = contact_para.add_run(' | ')
                        sep_run.font.size = Pt(10)
                        sep_run.font.name = 'Times New Roman'
                    
                    if part_type == 'linkedin':
                        # Add clickable LinkedIn hyperlink
                        self._add_hyperlink(contact_para, part_value, part_value.replace('https://', '').replace('http://', '').replace('www.', ''))
                    elif part_type == 'email':
                        # Add clickable email hyperlink
                        self._add_hyperlink(contact_para, f'mailto:{part_value}', part_value)
                    else:
                        run = contact_para.add_run(part_value)
                        run.font.size = Pt(10)
                        run.font.name = 'Times New Roman'
            else:
                # Legacy string format
                contact_run = contact_para.add_run(contact)
                contact_run.font.size = Pt(10)
                contact_run.font.name = 'Times New Roman'
        
        # Line 3: Target Role
        target_role = profile.get('target_role', '')
        if target_role:
            role_para = doc.add_paragraph()
            role_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            role_para.paragraph_format.space_after = Pt(6)
            role_run = role_para.add_run(target_role)
            role_run.bold = True
            role_run.font.size = Pt(11)
            role_run.font.name = 'Times New Roman'
        
        # Thick horizontal line
        self._add_word_horizontal_line(doc, thickness=2)

        # ============ PROFESSIONAL SUMMARY ============
        summary = profile.get('summary', {})
        summary_text = summary.get('optimized', '') if isinstance(summary, dict) else summary
        if summary_text:
            self._add_word_section_heading(doc, 'PROFESSIONAL SUMMARY')
            summary_para = doc.add_paragraph()
            summary_para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            summary_para.paragraph_format.space_after = Pt(4)
            summary_run = summary_para.add_run(summary_text)
            summary_run.font.size = Pt(10)
            summary_run.font.name = 'Times New Roman'

        # ============ TECHNICAL SKILLS ============
        tech_skills = cv_data.get('technical_skills', {})
        skills_list = tech_skills.get('optimized', []) if isinstance(tech_skills, dict) else tech_skills
        
        if skills_list:
            self._add_word_section_heading(doc, 'TECHNICAL SKILLS')
            
            if isinstance(skills_list, list):
                for skill_item in skills_list:
                    skill_para = doc.add_paragraph()
                    skill_para.paragraph_format.left_indent = Inches(0.2)
                    skill_para.paragraph_format.first_line_indent = Inches(-0.2)
                    skill_para.paragraph_format.space_after = Pt(2)
                    
                    if ':' in str(skill_item):
                        parts = str(skill_item).split(':', 1)
                        bullet_run = skill_para.add_run('• ')
                        bullet_run.font.size = Pt(10)
                        bullet_run.font.name = 'Times New Roman'
                        
                        cat_run = skill_para.add_run(parts[0].strip() + ':')
                        cat_run.bold = True
                        cat_run.font.size = Pt(10)
                        cat_run.font.name = 'Times New Roman'
                        
                        items_run = skill_para.add_run(parts[1])
                        items_run.font.size = Pt(10)
                        items_run.font.name = 'Times New Roman'
                    else:
                        skill_run = skill_para.add_run(f'• {skill_item}')
                        skill_run.font.size = Pt(10)
                        skill_run.font.name = 'Times New Roman'

        # ============ WORK EXPERIENCE ============
        work_exp = cv_data.get('work_experience', [])
        if work_exp:
            self._add_word_section_heading(doc, 'PROFESSIONAL EXPERIENCE')
            
            for idx, job in enumerate(work_exp):
                job_key = f"job_{idx}"
                
                # Job Header with table for alignment
                role = job.get('role', '')
                company = job.get('company', '')
                location = job.get('location', '')
                dates = job.get('dates', '')
                
                # Create table for job header
                table = doc.add_table(rows=1, cols=2)
                table.autofit = True
                table.allow_autofit = True
                
                # Left cell: Role | Company | Location
                left_cell = table.cell(0, 0)
                left_para = left_cell.paragraphs[0]
                
                role_run = left_para.add_run(role)
                role_run.bold = True
                role_run.font.size = Pt(10)
                role_run.font.name = 'Times New Roman'
                
                if company:
                    sep_run = left_para.add_run(' | ')
                    sep_run.font.size = Pt(10)
                    sep_run.font.name = 'Times New Roman'
                    comp_run = left_para.add_run(company)
                    comp_run.bold = True
                    comp_run.font.size = Pt(10)
                    comp_run.font.name = 'Times New Roman'
                
                if location:
                    sep_run = left_para.add_run(' | ')
                    sep_run.font.size = Pt(10)
                    sep_run.font.name = 'Times New Roman'
                    loc_run = left_para.add_run(location)
                    loc_run.font.size = Pt(10)
                    loc_run.font.name = 'Times New Roman'
                
                # Right cell: Dates
                right_cell = table.cell(0, 1)
                right_para = right_cell.paragraphs[0]
                right_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                date_run = right_para.add_run(dates)
                date_run.bold = True
                date_run.font.size = Pt(10)
                date_run.font.name = 'Times New Roman'
                
                # Bullets
                selected_bullet_ids = selected_bullets.get(job_key, [])
                for bullet in job.get('bullets', []):
                    if bullet['id'] in selected_bullet_ids:
                        bullet_text = bullet.get('optimized', '')
                        bullet_para = doc.add_paragraph()
                        bullet_para.paragraph_format.left_indent = Inches(0.2)
                        bullet_para.paragraph_format.first_line_indent = Inches(-0.2)
                        bullet_para.paragraph_format.space_after = Pt(2)
                        bullet_para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                        
                        # Parse and add text with bold support
                        self._add_formatted_text(bullet_para, f'• {bullet_text}')
                
                # Add small space after each job
                spacer = doc.add_paragraph()
                spacer.paragraph_format.space_after = Pt(4)

        # ============ EDUCATION ============
        education = cv_data.get('education', [])
        if education:
            self._add_word_section_heading(doc, 'EDUCATION')
            
            for edu in education:
                if isinstance(edu, dict):
                    degree = edu.get('degree', '')
                    university = edu.get('university', edu.get('school', ''))
                    location = edu.get('location', '')
                    dates = edu.get('dates', edu.get('date', ''))
                    details = edu.get('details', '')
                    
                    if degree or university:
                        # Create table for education line
                        table = doc.add_table(rows=1, cols=2)
                        
                        left_cell = table.cell(0, 0)
                        left_para = left_cell.paragraphs[0]
                        
                        if degree:
                            deg_run = left_para.add_run(degree)
                            deg_run.bold = True
                            deg_run.font.size = Pt(10)
                            deg_run.font.name = 'Times New Roman'
                        
                        if university:
                            if degree:
                                sep_run = left_para.add_run(' | ')
                                sep_run.font.size = Pt(10)
                            uni_run = left_para.add_run(university)
                            uni_run.font.size = Pt(10)
                            uni_run.font.name = 'Times New Roman'
                        
                        if location:
                            sep_run = left_para.add_run(' | ')
                            sep_run.font.size = Pt(10)
                            loc_run = left_para.add_run(location)
                            loc_run.font.size = Pt(10)
                            loc_run.font.name = 'Times New Roman'
                        
                        if dates:
                            right_cell = table.cell(0, 1)
                            right_para = right_cell.paragraphs[0]
                            right_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                            date_run = right_para.add_run(dates)
                            date_run.bold = True
                            date_run.font.size = Pt(10)
                            date_run.font.name = 'Times New Roman'
                    elif details:
                        edu_para = doc.add_paragraph(details)
                        edu_para.runs[0].font.size = Pt(10)
                        edu_para.runs[0].font.name = 'Times New Roman'
                else:
                    details = edu.get('details', str(edu))
                    edu_para = doc.add_paragraph(details)
                    if edu_para.runs:
                        edu_para.runs[0].font.size = Pt(10)
                        edu_para.runs[0].font.name = 'Times New Roman'

        # ============ CERTIFICATIONS ============
        certifications = cv_data.get('certifications', [])
        if certifications:
            self._add_word_section_heading(doc, 'CERTIFICATIONS')
            
            for cert in certifications:
                cert_para = doc.add_paragraph()
                cert_para.paragraph_format.left_indent = Inches(0.2)
                cert_para.paragraph_format.first_line_indent = Inches(-0.2)
                cert_para.paragraph_format.space_after = Pt(2)
                
                if isinstance(cert, dict):
                    cert_text = cert.get('details', cert.get('name', ''))
                    cert_url = cert.get('url', '')
                    
                    bullet_run = cert_para.add_run('• ')
                    bullet_run.font.size = Pt(10)
                    bullet_run.font.name = 'Times New Roman'
                    
                    if cert_url:
                        # Add hyperlink
                        self._add_hyperlink(cert_para, cert_url, cert_text)
                    else:
                        cert_run = cert_para.add_run(cert_text)
                        cert_run.font.size = Pt(10)
                        cert_run.font.name = 'Times New Roman'
                else:
                    cert_run = cert_para.add_run(f'• {cert}')
                    cert_run.font.size = Pt(10)
                    cert_run.font.name = 'Times New Roman'

        # Save to buffer
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer
    
    def _add_word_section_heading(self, doc: Document, text: str):
        """Add a styled section heading with underline to Word document"""
        heading_para = doc.add_paragraph()
        heading_para.paragraph_format.space_before = Pt(10)
        heading_para.paragraph_format.space_after = Pt(2)
        heading_run = heading_para.add_run(text)
        heading_run.bold = True
        heading_run.font.size = Pt(12)
        heading_run.font.name = 'Times New Roman'
        
        # Add horizontal line
        self._add_word_horizontal_line(doc, thickness=1.5)
    
    def _add_word_horizontal_line(self, doc: Document, thickness: float = 1):
        """Add a horizontal line to Word document"""
        para = doc.add_paragraph()
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.space_after = Pt(6)
        
        # Create bottom border for the paragraph
        pPr = para._p.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), str(int(thickness * 8)))  # Size in 1/8 points
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), '000000')
        pBdr.append(bottom)
        pPr.append(pBdr)
    
    def _add_formatted_text(self, paragraph, text: str):
        """Add text to paragraph with support for <b></b> bold tags"""
        import re
        
        # Split text by bold tags
        parts = re.split(r'(<b>.*?</b>)', text)
        
        for part in parts:
            if part.startswith('<b>') and part.endswith('</b>'):
                # Bold text
                bold_text = part[3:-4]  # Remove <b> and </b>
                run = paragraph.add_run(bold_text)
                run.bold = True
                run.font.size = Pt(10)
                run.font.name = 'Times New Roman'
            elif part:
                # Regular text
                run = paragraph.add_run(part)
                run.font.size = Pt(10)
                run.font.name = 'Times New Roman'
    
    def _add_hyperlink(self, paragraph, url: str, text: str):
        """Add a hyperlink to a paragraph"""
        # Get the document part
        part = paragraph.part
        r_id = part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
        
        # Create hyperlink element
        hyperlink = OxmlElement('w:hyperlink')
        hyperlink.set(qn('r:id'), r_id)
        
        # Create run element
        new_run = OxmlElement('w:r')
        rPr = OxmlElement('w:rPr')
        
        # Set color to blue
        color = OxmlElement('w:color')
        color.set(qn('w:val'), '0000EE')
        rPr.append(color)
        
        # Set underline
        u = OxmlElement('w:u')
        u.set(qn('w:val'), 'single')
        rPr.append(u)
        
        # Set font
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:ascii'), 'Times New Roman')
        rPr.append(rFonts)
        
        # Set size
        sz = OxmlElement('w:sz')
        sz.set(qn('w:val'), '20')  # 10pt = 20 half-points
        rPr.append(sz)
        
        new_run.append(rPr)
        
        # Add text
        text_elem = OxmlElement('w:t')
        text_elem.text = text
        new_run.append(text_elem)
        
        hyperlink.append(new_run)
        paragraph._p.append(hyperlink)
