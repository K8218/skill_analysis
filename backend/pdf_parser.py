import fitz  # PyMuPDF
import re


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """Extract text from PDF bytes using PyMuPDF."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text("text"))
        return "\n".join(text_parts)
    finally:
        doc.close()


def _split_skills(lines: list) -> list:
    """Split and deduplicate skills from lines."""
    items = []
    for line in lines:
        for token in re.split(r"[;,]", line):
            token = token.strip()
            if token:
                items.append(token)
    
    seen = set()
    result = []
    for skill in items:
        key = skill.lower()
        if key not in seen:
            seen.add(key)
            result.append(skill)
    return result


def parse_resume(text: str) -> dict:
    """Parse resume text and extract structured fields."""
    
    # DEBUG: Print first 300 characters to see the format
    print("=" * 60)
    print("EXTRACTED TEXT (first 300 chars):")
    print(text[:300])
    print("=" * 60)
    
    # Try multiple name patterns
    name = None
    name_patterns = [
        r"Name:\s*(.+)",                              # Standard: Name: John Doe
        r"^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)",        # First line capitalized name
        r"Candidate:\s*(.+)",                         # Alternative label
        r"Employee:\s*(.+)",                          # Alternative label
        r"Full Name:\s*(.+)",                         # Alternative label
    ]
    
    for pattern in name_patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            name = match.group(1).strip()
            print(f"✅ Name found with pattern: {pattern}")
            print(f"   Extracted name: {name}")
            break
    
    if not name:
        print("❌ Name NOT found in any pattern")
    
    # CPD Level
    cpd_level = re.search(r"CPD Level:\s*([A-Za-z0-9+\-\.]+)", text, re.IGNORECASE)
    
    # Skills
    skills_lines = re.findall(r"Skills:\s*(.+)", text, re.IGNORECASE)
    skills = _split_skills(skills_lines)
    
    # Experience
    experience = re.search(r"Experience:\s*([0-9]+(?:\+)?|[0-9]+-[0-9]+)\s*(?:years?)?", text, re.IGNORECASE)
    
    # Map experience to bands
    years = None
    if experience:
        token = experience.group(1)
        if "-" in token:
            years = token
        elif token.endswith("+"):
            years = token
        else:
            y = int(token)
            if y <= 2:
                years = "1-2"
            elif y <= 3:
                years = "2-3"
            elif y <= 4:
                years = "3-4"
            elif y <= 6:
                years = "5-6"
            else:
                years = "7+"

    return {
        "name": name,
        "cpd_level": cpd_level.group(1).strip() if cpd_level else None,
        "skills": skills,
        "experience_band": years
    }
