from __future__ import annotations

from typing import TYPE_CHECKING

from services.automation.base import ATSBot, ApplicationMaterials, ApplicationResult

if TYPE_CHECKING:
    from playwright.sync_api import Playwright


class GenericBot(ATSBot):
    """
    Best-effort automation for company career pages that don't use a known ATS.
    Opens the page, fills common form fields by label heuristics, then pauses
    for user review before submitting.

    Future versions can add dedicated subclasses for Workday, Greenhouse, Lever, etc.
    by extending ATSBot and overriding apply().
    """

    def __init__(self, playwright: Playwright):
        super().__init__(playwright)

    def apply(self, job_url: str, materials: ApplicationMaterials) -> ApplicationResult:
        page = self._context.new_page()
        try:
            page.goto(job_url, wait_until="domcontentloaded")
            page.wait_for_timeout(2000)

            filled = 0
            filled += self._try_fill_by_label(page, ["first name", "first_name", "fname"], materials.profile_name.split()[0])
            filled += self._try_fill_by_label(page, ["last name", "last_name", "lname"], materials.profile_name.split()[-1])
            filled += self._try_fill_by_label(page, ["email", "e-mail"], materials.profile_email)
            filled += self._try_fill_by_label(page, ["phone", "mobile", "telephone"], materials.profile_phone or "")
            filled += self._try_fill_by_label(page, ["cover letter", "coverletter", "cover_letter"], materials.cover_letter)

            # Leave the browser open for the user to review and submit manually
            return ApplicationResult(
                success=True,
                message=f"Filled {filled} field(s). Please review and submit in the browser window.",
            )

        except Exception as e:
            return ApplicationResult(success=False, message=str(e))
        # Intentionally do NOT close the page — user must review

    def _try_fill_by_label(self, page, label_variants: list[str], value: str) -> int:
        if not value:
            return 0
        for variant in label_variants:
            locator = page.get_by_label(variant, exact=False).first
            try:
                if locator.is_visible():
                    locator.fill(value)
                    return 1
            except Exception:
                continue
        return 0
