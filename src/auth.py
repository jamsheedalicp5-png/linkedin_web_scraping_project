from src.browser import launch_browser
from src.config import LINKEDIN_EMAIL, LINKEDIN_PASSWORD


def get_authenticated_page(playwright_instance):
    if not LINKEDIN_EMAIL or not LINKEDIN_PASSWORD:
        raise ValueError(
            "LinkedIn credentials are missing. Check LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env."
        )

    browser, context, page = launch_browser(playwright_instance)

    try:
        page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")

        email_input = page.locator("input[type='email']:visible").first
        password_input = page.locator("input[type='password']:visible").first

        email_input.wait_for(state="visible", timeout=15000)
        password_input.wait_for(state="visible", timeout=15000)

        email_input.fill(LINKEDIN_EMAIL)
        password_input.fill(LINKEDIN_PASSWORD)

        submit_btn = page.locator(
            "button[type='submit']:visible, input[type='submit']:visible, button:has-text('Sign in'):visible"
        ).first
        submit_btn.wait_for(state="visible", timeout=15000)
        submit_btn.click(timeout=15000)

        # Gives you up to 2 minutes to complete email verification if LinkedIn asks for a code
        page.wait_for_url("**/feed/**", timeout=120000)
        print("Login successful!")
        return browser, context, page
    except Exception:
        browser.close()
        raise