import requests


MARYLAND_JOBS_URL = "https://jobapscloud.com/MD/"


def fetch_maryland_jobs_page(timeout: int = 30) -> str:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }

    response = requests.get(MARYLAND_JOBS_URL, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response.text


if __name__ == "__main__":
    html = fetch_maryland_jobs_page()
    print(html[:2000])