"""
Playwright JIRA verification script for Claude Cap capstone.
Navigates to JIRA story EPMCDMETST-71343 using PAT Bearer auth,
captures a screenshot as evidence, and validates the page title.

Usage:
    JIRA_PERSONAL_TOKEN=<pat> python tests/verify-external.py

Exit codes:
    0 — PASSED: screenshot saved to artifacts/puppeteer-verification-evidence.png
    1 — FAILED: diagnostic screenshot saved to artifacts/puppeteer-verification-diagnostic.png
"""

import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

JIRA_URL = "https://jiraeu.epam.com/browse/EPMCDMETST-71343"
JIRA_HOST = "jiraeu.epam.com"
EVIDENCE_PATH = "artifacts/puppeteer-verification-evidence.png"
DIAGNOSTIC_PATH = "artifacts/puppeteer-verification-diagnostic.png"
EXPECTED_TITLE_FRAGMENT = "EPMCDMETST-71343"


def main():
    pat = os.environ.get("JIRA_PERSONAL_TOKEN")
    if not pat:
        print("ERROR: JIRA_PERSONAL_TOKEN environment variable is not set.", file=sys.stderr)
        sys.exit(1)

    Path("artifacts").mkdir(exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        def _inject_pat(route):
            if JIRA_HOST in route.request.url:
                route.continue_(headers={
                    **route.request.headers,
                    "authorization": f"Bearer {pat}",
                })
            else:
                route.continue_()

        page.route("**/*", _inject_pat)

        try:
            page.goto(JIRA_URL, wait_until="networkidle", timeout=30000)
            title = page.title()
            print(f"Page title: {title}")

            if EXPECTED_TITLE_FRAGMENT not in title:
                print(
                    f"FAILED: Title does not contain '{EXPECTED_TITLE_FRAGMENT}'.",
                    file=sys.stderr,
                )
                page.screenshot(path=DIAGNOSTIC_PATH, full_page=False)
                print(f"Diagnostic screenshot saved to {DIAGNOSTIC_PATH}")
                browser.close()
                sys.exit(1)

            page.screenshot(path=EVIDENCE_PATH, full_page=False)
            print(f"PASSED: Screenshot saved to {EVIDENCE_PATH}")

        except Exception as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            try:
                page.screenshot(path=DIAGNOSTIC_PATH, full_page=False)
                print(f"Diagnostic screenshot saved to {DIAGNOSTIC_PATH}")
            except Exception:
                pass
            browser.close()
            sys.exit(1)

        browser.close()


if __name__ == "__main__":
    main()
