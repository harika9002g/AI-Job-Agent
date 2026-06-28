import json
from pathlib import Path

import pdfplumber

from models.schemas import ProfileCreate
from services.ai.client import provider


def parse_resume_pdf(file_path: Path) -> ProfileCreate:
    """
    Extracts raw text from a PDF resume, then uses the AI provider to parse it
    into a structured ApplicantProfile. The parsed profile is stored
    in the database so the PDF never needs to be re-processed.
    """
    raw_text = _extract_text(file_path)
    return _structure_with_ai(raw_text)


def _extract_text(file_path: Path) -> str:
    lines = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                lines.append(text)
    return "\n".join(lines)


def _structure_with_ai(raw_text: str) -> ProfileCreate:
    prompt = f"""Extract structured information from this resume text.

RESUME:
{raw_text}

Return a JSON object with this exact schema:
{{
  "name": "<full name>",
  "email": "<email>",
  "phone": "<phone or null>",
  "location": "<city, state/country or null>",
  "summary": "<professional summary or null>",
  "skills": ["<skill1>", "<skill2>", ...],
  "experience": [
    {{
      "company": "<company name>",
      "title": "<job title>",
      "start_date": "<e.g. Jan 2020>",
      "end_date": "<e.g. Mar 2023 or null if current>",
      "bullets": ["<bullet 1>", "<bullet 2>", ...]
    }}
  ],
  "education": [
    {{
      "institution": "<university or school name>",
      "degree": "<e.g. Bachelor of Science>",
      "field": "<e.g. Computer Science or null>",
      "graduation_year": "<e.g. 2019 or null>"
    }}
  ]
}}

Return only valid JSON. No explanation."""

    raw = provider.generate(prompt, max_tokens=2048)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"AI provider returned non-JSON response: {exc}") from exc
    return ProfileCreate(**data)
