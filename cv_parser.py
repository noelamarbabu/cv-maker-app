"""
CV Parser Module - Extracts text from PDF and DOC files
"""
import PyPDF2
import docx
from typing import Optional


class CVParser:
    """Handles extraction of text from CV files"""

    @staticmethod
    def extract_from_pdf(file) -> str:
        """Extract text from PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")

    @staticmethod
    def extract_from_docx(file) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Error reading DOCX: {str(e)}")

    @staticmethod
    def extract_text(file, filename: str) -> str:
        """
        Extract text from uploaded file based on extension

        Args:
            file: Uploaded file object
            filename: Name of the file

        Returns:
            Extracted text content
        """
        if filename.lower().endswith('.pdf'):
            return CVParser.extract_from_pdf(file)
        elif filename.lower().endswith('.docx') or filename.lower().endswith('.doc'):
            return CVParser.extract_from_docx(file)
        else:
            raise ValueError("Unsupported file format. Please upload PDF or DOC/DOCX file.")
