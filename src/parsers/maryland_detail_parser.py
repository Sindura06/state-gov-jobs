from __future__ import annotations

import re
from datetime import datetime

import requests
from bs4 import BeautifulSoup


def fetch_job_detail(url: str, timeout: int = 30) -> str:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response.text


def parse_posting_date(html: str) -> datetime | None:
    soup = BeautifulSoup(html, "lxml")
    text = soup.get_text(" ", strip=True)

    match = re.search(
        r"Date\s+Opened\s+([0-9]{1,2}/[0-9]{1,2}/[0-9]{4}\s+[0-9]{1,2}:[0-9]{2}:[0-9]{2}\s+[AP]M)",
        text,
        re.IGNORECASE,
    )

    if match:
        date_str = match.group(1).strip()
        try:
            return datetime.strptime(date_str, "%m/%d/%Y %I:%M:%S %p")
        except ValueError:
            return None

    return None
if __name__ == "__main__":
    sample_url = "https://www.jobapscloud.com/MD/sup/bulpreview.asp?b=&R1=26&R2=004546&R3=0002"
    html = fetch_job_detail(sample_url)
    posting_date = parse_posting_date(html)
    print("Posting date:", posting_date)