from urllib.parse import urlencode

from src.auth import get_authenticated_page
from src.config import MAX_JOBS, SEARCH_KEYWORD, SEARCH_LOCATION

IGNORED_LINES = {
    "viewed",
    "applied",
    "easy apply",
    "promoted",
    "actively reviewing applicants",
}

BLOCKED_SUBSTRINGS = (
    "results",
    "how promoted jobs are ranked",
    "how ai search works",
    "activate premium",
)

WORKPLACE_MARKERS = ("(on-site)", "(remote)", "(hybrid)")


def _clean_title(line0: str, line1: str) -> str:
    title = (line1 or "").strip()
    if title:
        return title
    cleaned = line0.replace("Selected,", "").strip()
    if "(Verified job)" in cleaned:
        cleaned = cleaned.split("(Verified job)")[0].strip()
    return cleaned or "N/A"


def _is_valid_job(lines: list[str]) -> bool:
    joined = " | ".join(lines).lower()
    if any(bad in joined for bad in BLOCKED_SUBSTRINGS):
        return False
    has_selected = lines[0].startswith("Selected,")
    has_workplace = any(marker in joined for marker in WORKPLACE_MARKERS)
    return has_selected or has_workplace


def _parse_job_lines(lines: list[str]) -> dict | None:
    filtered = [
        ln.strip()
        for ln in lines
        if ln.strip() and ln.strip().lower() not in IGNORED_LINES and ln.strip() != "·"
    ]
    if len(filtered) < 3 or not _is_valid_job(filtered):
        return None

    if filtered[0].startswith("Selected,") and len(filtered) >= 4:
        title = _clean_title(filtered[0], filtered[1])
        company = filtered[2]
        location = filtered[3]
    else:
        title = filtered[0]
        company = filtered[1]
        location = filtered[2]

    if not title or not company:
        return None

    return {
        "title": title,
        "company": company,
        "location": location,
        "url": "",
    }


def _extract_visible_jobs(page) -> list[dict]:
    raw_blocks = page.evaluate(
        """() => {
            const els = [...document.querySelectorAll('div, li, article')];
            const results = [];
            for (const el of els) {
                const rect = el.getBoundingClientRect();
                if (rect.width < 150 || rect.height < 40 || rect.top < 80) continue;
                const txt = (el.innerText || '').trim();
                if (!txt || txt.length > 350) continue;
                const lines = txt.split('\\n').map(s => s.trim()).filter(Boolean);
                if (lines.length >= 3 && lines.length <= 8) {
                    results.push(lines);
                }
            }
            return results;
        }"""
    )

    parsed = []
    for lines in raw_blocks:
        job = _parse_job_lines(lines)
        if job:
            parsed.append(job)
    return parsed


def scrape_job_search(playwright_instance):
    browser, context, page = get_authenticated_page(playwright_instance)

    query = urlencode({
        "keywords": SEARCH_KEYWORD,
        "location": SEARCH_LOCATION,
    })
    search_url = f"https://www.linkedin.com/jobs/search/?{query}"

    jobs = []
    seen = set()

    try:
        page.goto(search_url, wait_until="domcontentloaded")
        page.wait_for_timeout(4000)

        for _ in range(6):
            for job in _extract_visible_jobs(page):
                dedupe_key = (
                    job["title"].lower(),
                    job["company"].lower(),
                    job["location"].lower(),
                )
                if dedupe_key not in seen:
                    seen.add(dedupe_key)
                    job["url"] = page.url
                    jobs.append(job)
                    if len(jobs) >= MAX_JOBS:
                        return jobs

            # Scroll down the page / left job list to reveal more cards
            page.mouse.move(300, 450)
            page.mouse.wheel(0, 900)
            page.wait_for_timeout(1500)

    finally:
        browser.close()

    return jobs