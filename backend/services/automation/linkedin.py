from __future__ import annotations

from typing import TYPE_CHECKING

from services.automation.base import ATSBot, ApplicationMaterials, ApplicationResult

if TYPE_CHECKING:
    from playwright.sync_api import Playwright


class LinkedInBot(ATSBot):
    """
    Automates LinkedIn Easy Apply submissions.
    Only works on jobs that have the Easy Apply button — not external links.
    """

    def __init__(self, playwright: Playwright):
        super().__init__(playwright)

    def apply(self, job_url: str, materials: ApplicationMaterials) -> ApplicationResult:
        page = self._context.new_page()
        try:
            page.goto(job_url, wait_until="domcontentloaded")
            page.wait_for_timeout(2000)

            # Detect Easy Apply button
            easy_apply_btn = page.locator("button:has-text('Easy Apply')").first
            if not easy_apply_btn.is_visible():
                return ApplicationResult(
                    success=False,
                    message="Easy Apply button not found. This may be an external application.",
                )

            easy_apply_btn.click()
            page.wait_for_timeout(1500)

            # Walk through the multi-step Easy Apply modal
            result = self._walk_application_steps(page, materials)
            return result

        except Exception as e:
            return ApplicationResult(success=False, message=str(e))
        finally:
            page.close()

    def _walk_application_steps(
        self, page, materials: ApplicationMaterials
    ) -> ApplicationResult:
        """
        Iterates through Easy Apply modal steps.
        Each step may ask for contact info, resume, cover letter, or screening questions.
        """
        max_steps = 10
        for step in range(max_steps):
            page.wait_for_timeout(1000)

            # Fill contact info fields if present
            self._fill_if_present(page, "input[id*='phoneNumber']", materials.profile_phone or "")

            # Attach cover letter text to any visible textarea
            cover_letter_area = page.locator("textarea").first
            if cover_letter_area.is_visible():
                cover_letter_area.fill(materials.cover_letter)

            # Check for Submit button (final step)
            submit_btn = page.locator("button:has-text('Submit application')").first
            if submit_btn.is_visible():
                submit_btn.click()
                page.wait_for_timeout(2000)
                return ApplicationResult(success=True, message="Application submitted via LinkedIn Easy Apply.")

            # Check for Next / Review button to advance
            next_btn = page.locator("button:has-text('Next'), button:has-text('Review')").first
            if next_btn.is_visible():
                next_btn.click()
            else:
                break

        return ApplicationResult(
            success=False, message="Could not complete all Easy Apply steps automatically."
        )

    def _fill_if_present(self, page, selector: str, value: str) -> None:
        locator = page.locator(selector).first
        if locator.is_visible() and value:
            locator.fill(value)
