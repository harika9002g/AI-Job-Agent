import json

from models.schemas import MatchAnalysis, ProfileOut
from services.ai.client import provider


def analyze_match(profile: ProfileOut, job_description: str) -> MatchAnalysis:
    """
    Step 1 in the application pipeline.
    Scores how well the applicant's profile matches a job description
    and identifies strengths, gaps, and missing skills.
    """
    profile_summary = _format_profile(profile)

    prompt = f"""You are an expert technical recruiter. Analyze how well this candidate matches the job description.

CANDIDATE PROFILE:
{profile_summary}

JOB DESCRIPTION:
{job_description}

Respond with a JSON object matching this exact schema:
{{
  "score": <float 0.0 to 1.0>,
  "matched_skills": [<skills the candidate has that the job requires>],
  "missing_skills": [<skills the job requires that the candidate lacks>],
  "strengths": [<2-4 specific reasons this candidate is a strong fit>],
  "gaps": [<2-4 specific gaps or concerns>],
  "recommendation": "<one sentence summary of fit>"
}}

Return only valid JSON. No explanation."""

    raw = provider.generate(prompt, max_tokens=1024)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"AI provider returned non-JSON response: {exc}") from exc
    return MatchAnalysis(**data)


def _format_profile(profile: ProfileOut) -> str:
    lines = [
        f"Name: {profile.name}",
        f"Location: {profile.location or 'Not specified'}",
        f"Summary: {profile.summary or 'Not provided'}",
        f"Skills: {', '.join(profile.skills)}",
        "",
        "Experience:",
    ]
    for exp in profile.experience:
        lines.append(f"  - {exp.title} at {exp.company} ({exp.start_date} – {exp.end_date or 'Present'})")
        for bullet in exp.bullets:
            lines.append(f"      • {bullet}")
    lines.append("")
    lines.append("Education:")
    for edu in profile.education:
        lines.append(f"  - {edu.degree} in {edu.field or 'N/A'}, {edu.institution} ({edu.graduation_year or 'N/A'})")
    return "\n".join(lines)
