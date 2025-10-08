import fitz  # PyMuPDF
import re


def extract_text_from_pdf_bytes(pdf_bytes: bytes):
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text


def parse_resume(text: str) -> dict:
    name = re.search(r"Name:\s*(.+)", text)
    cpd_level = re.search(r"CPD Level:\s*(.+)", text)
    skills = re.findall(r"Skills:\s*(.+)", text)

    return {
        "name": name.group(1) if name else None,
        "cpd_level": cpd_level.group(1) if cpd_level else None,
        "skills": skills
    }
