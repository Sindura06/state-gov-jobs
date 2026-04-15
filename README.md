# State Government Jobs Scraper

An end-to-end data pipeline and review tool for scraping U.S. state government job postings, storing them in PostgreSQL, enriching them with posting dates from detail pages, and reviewing them through a Streamlit interface.

---

## What this project does

This project currently supports Maryland as the first working state source and is designed to scale to other state portals later.

It can:

- scrape Maryland state job listings from the public portal  
- parse listing-level fields like title, agency, location, salary, and closing date  
- visit each job detail page to extract posting date  
- store jobs in PostgreSQL  
- avoid duplicate inserts  
- provide a Streamlit review UI to:
  - search jobs  
  - filter by state  
  - filter by posted time  
  - filter by review status  
  - mark jobs as keep, discard, or review later  

---

## Current features

- PostgreSQL database with Docker  
- SQLAlchemy models  
- Portal registry seeding  
- Maryland listing-page scraper  
- Maryland detail-page posting-date extraction  
- Duplicate handling in pipeline  
- Streamlit review dashboard  

### Timeline filters

- Last 1 hour  
- Last 2 hours  
- Last 3 hours  
- Last 6 hours  
- Last 12 hours  
- Last 24 hours  
- Last 7 days  
- Last 10 days  
- Last 30 days  

---

## Project structure

```text
state-gov-jobs/
├── app.py
├── config/
│   ├── portals.yaml
│   └── settings.py
├── db/
│   ├── base.py
│   ├── session.py
│   └── models/
│       ├── job.py
│       └── portal.py
├── scripts/
│   ├── init_db.py
│   └── seed_portals.py
├── src/
│   ├── crawlers/
│   │   └── maryland_crawler.py
│   ├── parsers/
│   │   ├── maryland_parser.py
│   │   └── maryland_detail_parser.py
│   └── pipelines/
│       └── maryland_pipeline.py
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Tech stack

- Python  
- SQLAlchemy  
- PostgreSQL  
- Docker  
- Streamlit  
- BeautifulSoup  
- Requests  

---

## How to run locally

### 1. Clone the repo

```bash
git clone https://github.com/Sindura06/state-gov-jobs.git
cd state-gov-jobs
```

---

### 2. Create environment

```bash
python -m venv venv
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

Conda (optional):

```bash
conda create -n statejobs python=3.11 -y
conda activate statejobs
```

---

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

---

### 4. Create `.env` file

```env
APP_ENV=development
DB_HOST=localhost
DB_PORT=5432
DB_NAME=state_jobs
DB_USER=postgres
DB_PASSWORD=postgres
```

---

### 5. Start PostgreSQL

Make sure Docker is running:

```bash
docker compose up -d
```

Check:

```bash
docker ps
```

---

### 6. Initialize database

```bash
PYTHONPATH=. python scripts/init_db.py
```

---

### 7. Seed portals

```bash
PYTHONPATH=. python scripts/seed_portals.py
```

---

### 8. (If needed) Add missing columns

```bash
docker exec -it state_jobs_postgres psql -U postgres -d state_jobs
```

```sql
ALTER TABLE job_postings ADD COLUMN review_status VARCHAR(50);
ALTER TABLE job_postings ADD COLUMN posting_date TIMESTAMP;
```

```sql
\q
```

---

### 9. Run pipeline

```bash
PYTHONPATH=. python src/pipelines/maryland_pipeline.py
```

---

### 10. Run UI

```bash
PYTHONPATH=. streamlit run app.py
```

---

## How the pipeline works

1. Fetch listing page  
2. Parse job rows  
3. Collect detail URLs  
4. Visit detail pages  
5. Extract posting date  
6. Store enriched jobs in PostgreSQL  
7. Review in UI  

---

## Review workflow

Each job can be marked as:

- keep  
- discard  
- review later  
- unreviewed  

---

## Notes

- Maryland jobs may show older posting dates because listings stay open for long periods  
- Timeline filter uses:
  - `posting_date` (preferred)
  - fallback to `first_seen_at`  

---

## Future improvements

- Add more states  
- Salary normalization  
- Experience-level extraction  
- Experience filters (0–1, 1–3, etc.)  
- Job category classification  
- API layer (FastAPI)  
- Deployment  

---

## Author

Built as a data engineering + product-focused job intelligence system for public-sector job discovery.
