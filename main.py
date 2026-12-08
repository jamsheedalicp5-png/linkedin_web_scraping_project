from playwright.sync_api import sync_playwright

from src.scraper import scrape_job_search
from src.utils import save_jobs
from src.webhook import send_to_webhook


def main():
    print("Starting LinkedIn Job Scraper...")

    with sync_playwright() as playwright:
        jobs = scrape_job_search(playwright)

    print(f"Found {len(jobs)} jobs.")

    new_jobs = save_jobs(jobs)

    if new_jobs:
        send_to_webhook(new_jobs)
    else:
        print("No new jobs to send to webhook.")

    print("Scraping completed!")


if __name__ == "__main__":
    main()