import sys

from crewai.tools import tool
from docx import Document

@tool
def docx_reader_tool(file_path: str) -> str:
    """Reads a Word document and returns its text content."""
    # logger.info(f"[📂 docx_reader_tool] Starting extraction from -->>>>: {file_path}")
    print(f"[📂 docx_reader_tool] Starting extraction from -->>>>: {file_path}")
    try:
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
        return text or "The document appears to be empty."
    except Exception as e:
        return f"Error reading document: {e}"
