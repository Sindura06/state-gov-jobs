from __future__ import annotations

from datetime import datetime
from typing import Any

from db.models.job import JobPosting
from db.models.portal import Portal
from db.session import SessionLocal
from src.crawlers.maryland_crawler import fetch_maryland_jobs_page
from src.parsers.maryland_parser import parse_maryland_jobs
from src.parsers.maryland_detail_parser import fetch_job_detail, parse_posting_date


MARYLAND_STATE_CODE = "MD"


def parse_closing_date(value: str | None) -> datetime | None:
    if not value:
        return None

    formats = [
        "%A, %B %d, %Y %I:%M %p",
        "%A %B %d, %Y %I:%M %p",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value.strip(), fmt)
        except ValueError:
            continue

    return None


def get_maryland_portal(db) -> Portal:
    portal = db.query(Portal).filter(Portal.state_code == MARYLAND_STATE_CODE).first()
    if not portal:
        raise ValueError("Maryland portal not found in portals table. Seed portals first.")
    return portal


def job_exists(db, portal_id: int, job_id: str | None, source_url: str) -> bool:
    query = db.query(JobPosting).filter(JobPosting.portal_id == portal_id)

    if job_id:
        existing = query.filter(JobPosting.job_id == job_id).first()
        if existing:
            return True

    existing = query.filter(JobPosting.source_url == source_url).first()
    return existing is not None


def insert_jobs(db, portal_id: int, jobs: list[dict[str, Any]]) -> tuple[int, int]:
    inserted = 0
    skipped = 0
    now = datetime.utcnow()

    for idx, job in enumerate(jobs, start=1):
        job_id = job.get("job_id")
        source_url = job.get("source_url")

        if not source_url:
            skipped += 1
            continue

        if job_exists(db, portal_id, job_id, source_url):
            skipped += 1
            continue

        detail_html = fetch_job_detail(source_url)
        posting_date = parse_posting_date(detail_html)

        print(f"[{idx}] job_id={job_id}")
        print(f"[{idx}] source_url={source_url}")
        print(f"[{idx}] posting_date={posting_date}")

        job_row = JobPosting(
            portal_id=portal_id,
            job_id=job_id,
            title=job["title"],
            agency=job.get("agency"),
            location=job.get("location"),
            posting_date=posting_date,
            closing_date=parse_closing_date(job.get("closing_date")),
            description=None,
            source_url=source_url,
            first_seen_at=now,
            last_seen_at=now,
        )

        db.add(job_row)
        inserted += 1

        if idx >= 5:
            break

    db.commit()
    return inserted, skipped

def run_maryland_pipeline() -> None:
    html = fetch_maryland_jobs_page()
    jobs = parse_maryland_jobs(html)

    print(f"Fetched and parsed {len(jobs)} Maryland jobs")

    db = SessionLocal()

    try:
        portal = get_maryland_portal(db)
        inserted, skipped = insert_jobs(db, portal.id, jobs)

        print(f"Inserted {inserted} new jobs")
        print(f"Skipped {skipped} existing/invalid jobs")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run_maryland_pipeline()