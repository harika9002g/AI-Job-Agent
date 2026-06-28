from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from playwright.sync_api import BrowserContext, Playwright

# Persistent browser profile so the user only logs in once
BROWSER_PROFILE_DIR = Path(__file__).parent.parent.parent / ".browser_profile"


@dataclass
class ApplicationMaterials:
    tailored_resume: str
    cover_letter: str
    profile_name: str
    profile_email: str
    profile_phone: str | None


@dataclass
class ApplicationResult:
    success: bool
    message: str


class ATSBot(ABC):
    """
    Abstract base class for all ATS automation bots.
    Each subclass targets a specific job portal (LinkedIn, Workday, Greenhouse, etc.).

    The browser context uses a persistent profile so the user only needs to
    authenticate once — credentials are never stored by this application.
    """

    def __init__(self, playwright: Playwright):
        self._playwright = playwright
        self._context: BrowserContext = self._launch_persistent_context()

    def _launch_persistent_context(self) -> BrowserContext:
        BROWSER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        return self._playwright.chromium.launch_persistent_context(
            str(BROWSER_PROFILE_DIR),
            headless=False,  # User must be able to see and interact when needed
            channel="chrome",
        )

    @abstractmethod
    def apply(self, job_url: str, materials: ApplicationMaterials) -> ApplicationResult:
        """Navigate to the job URL and submit the application."""
        ...

    def close(self) -> None:
        self._context.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
