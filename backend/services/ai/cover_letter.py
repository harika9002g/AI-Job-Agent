from models.schemas import MatchAnalysis, ProfileOut
from services.ai.client import provider


def generate_cover_letter(
    profile: ProfileOut,
    job_title: str,
    company: str,
    job_description: str,
    match_analysis: MatchAnalysis,
) -> str:
    """
    Step 3 in the application pipeline.
    Generates a concise, tailored cover letter using the match analysis
    to emphasize strengths and address key requirements.
    """
    prompt = f"""You are a professional cover letter writer. Write a tailored cover letter for this candidate.

ROLE: {job_title} at {company}

CANDIDATE:
- Name: {profile.name}
- Summary: {profile.summary or 'Not provided'}
- Top skills: {', '.join(profile.skills[:8])}

MATCH ANALYSIS:
- Fit score: {match_analysis.score:.0%}
- Key strengths: {', '.join(match_analysis.strengths)}
- Gaps: {', '.join(match_analysis.gaps)}

JOB DESCRIPTION (excerpt):
{job_description[:1500]}

Instructions:
1. Write 3 paragraphs: hook/fit statement, specific evidence from experience, closing.
2. Be concrete — reference actual experience, not generic claims.
3. Keep it under 300 words.
4. Professional but not stiff in tone.
5. Do NOT use hollow phrases like "I am passionate about" or "I believe I would be a great fit".
6. Address the letter to "Hiring Manager" since we don't know the recruiter's name."""

    return provider.generate(prompt, max_tokens=1024)
