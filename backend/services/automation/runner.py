from services.automation.base import ApplicationMaterials, ApplicationResult


class AutomationUnavailable(Exception):
    """Raised when the Playwright package is not installed."""


def detect_ats(url: str) -> str:
    """Classify a job URL to its ATS type."""
    if "linkedin.com" in url:
        return "linkedin"
    return "generic"


def run_application(
    job_url: str,
    ats_type: str,
    materials: ApplicationMaterials,
) -> ApplicationResult:
    """
    Select the correct bot for the given ATS type and execute the application.
    Raises AutomationUnavailable if Playwright is not installed.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise AutomationUnavailable(
            "Browser automation is unavailable. Run: playwright install chromium"
        ) from exc

    from services.automation.linkedin import LinkedInBot
    from services.automation.generic import GenericBot

    with sync_playwright() as pw:
        bot = LinkedInBot(pw) if ats_type == "linkedin" else GenericBot(pw)
        return bot.apply(job_url, materials)
