"""
Resume Parser
Extracts plain text from PDF, DOCX, and TXT files.
"""
import io


def parse_resume_file(content: bytes, content_type: str, filename: str = "") -> str:
    """Parse resume file bytes into plain text."""

    if content_type == "text/plain":
        return content.decode("utf-8", errors="ignore")

    elif content_type == "application/pdf":
        return _parse_pdf(content)

    elif "wordprocessingml" in content_type or (filename and filename.endswith(".docx")):
        return _parse_docx(content)

    return content.decode("utf-8", errors="ignore")


def _parse_pdf(content: bytes) -> str:
    try:
        import pdfminer.high_level as pdfminer
        return pdfminer.extract_text(io.BytesIO(content))
    except ImportError:
        pass

    try:
        import fitz  # PyMuPDF
        doc = fitz.open(stream=content, filetype="pdf")
        return "\n".join(page.get_text() for page in doc)
    except ImportError:
        pass

    return "[PDF parsing failed - install pdfminer.six or pymupdf]"


def _parse_docx(content: bytes) -> str:
    try:
        import docx2txt
        import tempfile, os
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
            tmp.write(content)
            tmp_path = tmp.name
        text = docx2txt.process(tmp_path)
        os.unlink(tmp_path)
        return text
    except ImportError:
        pass

    try:
        from docx import Document
        doc = Document(io.BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs)
    except ImportError:
        pass

    return "[DOCX parsing failed - install docx2txt or python-docx]"
