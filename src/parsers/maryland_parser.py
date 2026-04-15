from typing import Any
from bs4 import BeautifulSoup


def parse_maryland_jobs(html: str) -> list[dict[str, Any]]:
    soup = BeautifulSoup(html, "lxml")
    jobs: list[dict[str, Any]] = []

    rows = soup.find_all("tr")

    for row in rows:
        title_tag = row.find("a", class_="JobTitle")
        jobnum_tag = row.find("a", class_="JobNum")
        loc_tag = row.find("td", class_="Locs")
        dept_tag = row.find("td", class_="Dept")
        salary_tag = row.find("td", class_="Salary")

        if not title_tag or not jobnum_tag:
            continue

        title = title_tag.get_text(strip=True)
        job_id = jobnum_tag.get_text(strip=True)
        source_url = title_tag.get("href")

        if source_url and not source_url.startswith("http"):
            source_url = f"https://www.jobapscloud.com{source_url}"

        location = loc_tag.get_text(strip=True) if loc_tag else None
        agency = dept_tag.get_text(strip=True) if dept_tag else None
        salary = salary_tag.get_text(strip=True) if salary_tag else None

        # closing date is plain td (5th column)
        tds = row.find_all("td")
        closing_date = None
        if len(tds) >= 4:
            closing_date = tds[3].get_text(" ", strip=True)

        jobs.append({
            "job_id": job_id,
            "title": title,
            "location": location,
            "agency": agency,
            "salary": salary,
            "closing_date": closing_date,
            "source_url": source_url
        })

    return jobs


if __name__ == "__main__":
    from src.crawlers.maryland_crawler import fetch_maryland_jobs_page

    html = fetch_maryland_jobs_page()
    jobs = parse_maryland_jobs(html)

    print(f"Parsed {len(jobs)} jobs")

    for job in jobs[:10]:
        print("-" * 80)
        for k, v in job.items():
            print(f"{k}: {v}")