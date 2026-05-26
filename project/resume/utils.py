import requests
import pdfplumber
import docx
import spacy

# Load the spaCy model for named entity recognition (NER)
nlp = spacy.load("en_core_web_sm")


def extract_text_from_pdf(pdf_file):
    """ Extracts text from PDF files."""
    text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text.strip()

def extract_text_from_docx(docx_file):
    """ Extracts text from DOCX files."""
    doc = docx.Document(docx_file)
    return "\n".join([para.text for para in doc.paragraphs]).strip()

def parse_resume(file_or_path):
    """Accepts either a file object or file path, extracts text, and returns structured data."""
    if isinstance(file_or_path, str):
        file_path = file_or_path
        file_extension = file_path.split('.')[-1].lower()

        with open(file_path, 'rb') as f:
            content = f.read()
    else:
        file_extension = file_or_path.name.split('.')[-1].lower()
        content = file_or_path.read()

    extracted_text = ""

    if file_extension == 'pdf':
        from io import BytesIO
        extracted_text = extract_text_from_pdf(BytesIO(content))
    elif file_extension == 'docx':
        from io import BytesIO
        extracted_text = extract_text_from_docx(BytesIO(content))
    else:
        return None

    return {
        "raw_text": extracted_text,
        "summary": extracted_text[:500]
    }


def extract_skills_from_text(text):
    """ Extracts skills from the text using a predefined list of skills."""
    skills = [
        # IT & Tech
        "python", "java", "javascript", "Java", "sql", "c++", "html", "css",
        "machine learning", "data science", "cloud computing", "devops", "react", "node.js", "docker", "kubernetes",
        "cybersecurity", "blockchain", "typescript", "flutter", "ui/ux design", "agile", "scrum",
        
        # Healthcare
        "patient care", "emr", "clinical research", "phlebotomy", "telemedicine", "medical coding", "nursing", 
        "healthcare administration", "dental assisting", "radiology", "first aid", "cpr",

        # Education
        "lesson planning", "curriculum development", "classroom management", "e-learning", "educational technology", 
        "online teaching", "special education", "assessment design", "instructional design",

        # Business & Finance
        "financial analysis", "accounting", "budgeting", "forecasting", "payroll", "taxation", 
        "investment analysis", "quickbooks", "sap", "erp", "ms excel", "data entry", "risk management",

        # Sales & Marketing
        "digital marketing", "seo", "sem", "content marketing", "social media marketing", "salesforce", 
        "crm", "market research", "lead generation", "branding", "email marketing", "copywriting",

        # Creative & Design
        "graphic design", "adobe photoshop", "adobe illustrator", "canva", "video editing", "animation", 
        "3d modeling", "autocad", "figma", "creative writing", "photography", "content creation",

        # Engineering & Manufacturing
        "mechanical design", "cad", "cam", "solidworks", "matlab", "ansys", "quality control", 
        "six sigma", "lean manufacturing", "robotics", "industrial automation",

        # Logistics & Supply Chain
        "supply chain management", "logistics", "inventory management", "warehouse operations", 
        "procurement", "sap mm", "fleet management",

        # Soft Skills (increasingly listed explicitly)
        "communication", "teamwork", "problem solving", "critical thinking", "leadership", 
        "adaptability", "time management", "conflict resolution", "creativity", "negotiation"
    ]
    doc = nlp(text)

    # Extract skills based on predefined list
    extracted_skills = [skill for skill in skills if skill.lower() in text.lower()]
    return extracted_skills
import re

def extract_certifications(text):
    """
    Extracts certifications from the resume text using simple keyword patterns.
    """
    cert_keywords = [
        "certified", "certification", "certificate", "diploma",
        "AWS", "Azure", "Google Cloud", "GCP", "PMP", "Scrum Master",
        "Cisco", "Microsoft", "Coursera", "edX", "Udemy"
    ]
    
    lines = text.split("\n")
    certifications = []

    for line in lines:
        line = line.strip()
        for keyword in cert_keywords:
            if keyword.lower() in line.lower():
                certifications.append(line)
                break  # Move to next line if a keyword matched

    return list(set(certifications))  # Remove duplicates


from dateutil import parser
from datetime import datetime
import re

def extract_experience(text):
    experience = []
    lines = text.split('\n')

    for i, line in enumerate(lines):
        if any(role in line.lower() for role in ['engineer', 'developer', 'intern', 'designer']):
            title_company = line.strip()
            date_line = lines[i + 1].strip() if i + 1 < len(lines) else ''

            # Split by dash (– or -)
            date_parts = [part.strip() for part in re.split(r'\s*[-–]\s*', date_line)]
            if len(date_parts) == 2:
                try:
                    start_date = parser.parse(date_parts[0], fuzzy=True)
                    if "present" in date_parts[1].lower():
                        end_date = datetime.now()
                        end_display = "Present"
                    else:
                        end_date = parser.parse(date_parts[1], fuzzy=True)
                        end_display = end_date.strftime('%B %d, %Y')

                    # Duration calculation
                    delta_months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
                    years, months = divmod(delta_months, 12)
                    duration = f"{years} year{'s' if years != 1 else ''}, {months} month{'s' if months != 1 else ''}"

                    role = f"{title_company} ({start_date.strftime('%B %d, %Y')} - {end_display}) — {duration}"
                    experience.append(role)

                except Exception as e:
                    # Optional: print or log the issue
                    print(f"⚠️ Skipped parsing experience line due to error: {e}")
                    continue

    return experience

import re
import requests
from django.conf import settings

def fetch_interview_questions_mcq(skill,certifications=None):
    """Fetch MCQ interview questions with choices and correct answer using NVIDIA Nemotron API."""
    api_url = "https://integrate.api.nvidia.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.NEMOTRON_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = (
        f"Generate 5 multiple-choice questions for the topic: {skill}, considering the candidate holds certifications in: {', '.join(certifications)}. "
        "Each question must have four options labeled A-D. Clearly indicate the correct answer as 'Correct Answer: X'."
    )

    payload = {
        "model": "meta/llama-4-maverick-17b-128e-instruct",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.5,
        "top_p": 1,
        "max_tokens": 1024,
        "stream": False
    }

    response = requests.post(api_url, headers=headers, json=payload)

    if response.status_code != 200:
        return [f"API Error: {response.status_code} - {response.text}"]

    data = response.json()
    questions = []

    for choice in data.get("choices", []):
        raw_text = choice["message"]["content"]
        blocks = re.split(r'\*\*Question \d+:.*?\*\*', raw_text)[1:]  # split blocks
        titles = re.findall(r'\*\*Question \d+:(.*?)\*\*', raw_text)

        for i, block in enumerate(blocks):
            lines = [line.strip() for line in block.strip().split("\n") if line.strip()]
            question_text = lines[0] if lines else ""
            options = [line for line in lines[1:] if re.match(r"^[A-D]\)", line)]
            correct_line = next((l for l in lines if "Correct Answer" in l), "")
            correct_match = re.search(r"Correct Answer:\s*([A-D])", correct_line, re.I)
            correct = correct_match.group(1).upper() if correct_match else ""

            if len(options) == 4:
                questions.append({
                    "question": f"{titles[i]} - {question_text}" if i < len(titles) else question_text,
                    "A": options[0][2:].strip(),
                    "B": options[1][2:].strip(),
                    "C": options[2][2:].strip(),
                    "D": options[3][2:].strip(),
                    "correct": correct
                })

    return questions if questions else ["No proper MCQs found."]
