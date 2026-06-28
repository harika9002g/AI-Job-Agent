from models.schemas import MatchAnalysis, ProfileOut
from services.ai.client import provider


def tailor_resume(
    profile: ProfileOut,
    job_description: str,
    match_analysis: MatchAnalysis,
) -> str:
    """
    Step 2 in the application pipeline.
    Rewrites the applicant's resume bullets and summary to best match
    the job description, informed by the prior match analysis.
    Returns plain text suitable for copy-paste or further formatting.
    """
    prompt = f"""You are a professional resume writer. Rewrite the candidate's resume to be tailored for this specific job.

MATCH ANALYSIS:
- Score: {match_analysis.score:.0%}
- Strengths to emphasize: {', '.join(match_analysis.strengths)}
- Gaps to address or reframe: {', '.join(match_analysis.gaps)}
- Missing skills to acknowledge if present in experience: {', '.join(match_analysis.missing_skills)}

JOB DESCRIPTION:
{job_description}

CANDIDATE PROFILE:
Name: {profile.name}
Email: {profile.email}
Phone: {profile.phone or ''}
Location: {profile.location or ''}

ORIGINAL SUMMARY:
{profile.summary or ''}

EXPERIENCE:
{_format_experience(profile)}

EDUCATION:
{_format_education(profile)}

SKILLS: {', '.join(profile.skills)}

Instructions:
1. Rewrite the summary (3-4 sentences) to directly address this role.
2. Rewrite experience bullets using strong action verbs and metrics where possible.
3. Reorder or highlight skills relevant to this job.
4. Do NOT invent experience or credentials the candidate does not have.
5. Output clean plain text in resume format. Use clear section headers."""

    return provider.generate(prompt, max_tokens=2048)


def _format_experience(profile: ProfileOut) -> str:
    lines = []
    for exp in profile.experience:
        lines.append(f"{exp.title} | {exp.company} | {exp.start_date} – {exp.end_date or 'Present'}")
        for bullet in exp.bullets:
            lines.append(f"  • {bullet}")
    return "\n".join(lines)


def _format_education(profile: ProfileOut) -> str:
    lines = []
    for edu in profile.education:
        lines.append(f"{edu.degree} in {edu.field or 'N/A'} — {edu.institution} ({edu.graduation_year or 'N/A'})")
    return "\n".join(lines)
