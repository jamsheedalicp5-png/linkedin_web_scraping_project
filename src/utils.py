import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_JOBS_FILE = BASE_DIR / "src" / "data" / "jobs.json"


def _job_key(job: dict) -> tuple:
    url = (job.get("url") or "").strip()
    if url:
        return ("url", url)
    return (
        "fields",
        (job.get("title") or "").strip().lower(),
        (job.get("company") or "").strip().lower(),
        (job.get("location") or "").strip().lower(),
    )


def load_jobs(filename=DEFAULT_JOBS_FILE) -> list[dict]:
    path = Path(filename)
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)
        return data if isinstance(data, list) else []


def save_jobs(jobs, filename=DEFAULT_JOBS_FILE) -> list[dict]:
    path = Path(filename)
    os.makedirs(path.parent, exist_ok=True)

    existing_jobs = load_jobs(path)
    seen_keys = {_job_key(item) for item in existing_jobs}

    new_jobs = []
    for job in jobs:
        key = _job_key(job)
        if key not in seen_keys:
            seen_keys.add(key)
            new_jobs.append(job)

    merged_jobs = existing_jobs + new_jobs

    with open(path, "w", encoding="utf-8") as file:
        json.dump(merged_jobs, file, indent=4, ensure_ascii=False)

    print(f"{len(new_jobs)} new jobs added ({len(merged_jobs)} total in {path})")
    return new_jobs