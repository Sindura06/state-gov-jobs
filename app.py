from __future__ import annotations

from datetime import datetime, timedelta, timezone

import streamlit as st
from sqlalchemy import or_

from db.models.job import JobPosting
from db.models.portal import Portal
from db.session import SessionLocal


st.set_page_config(page_title="State Job Review Panel", layout="wide")
st.title("State Government Job Posting")


def utc_now_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def get_states():
    db = SessionLocal()
    try:
        states = (
            db.query(Portal.state_code, Portal.state_name)
            .order_by(Portal.state_name)
            .all()
        )
        return states
    finally:
        db.close()


def get_review_summary():
    db = SessionLocal()
    try:
        total_jobs = db.query(JobPosting).count()
        keep_count = db.query(JobPosting).filter(JobPosting.review_status == "keep").count()
        discard_count = db.query(JobPosting).filter(JobPosting.review_status == "discard").count()
        review_later_count = (
            db.query(JobPosting).filter(JobPosting.review_status == "review_later").count()
        )
        unreviewed_count = db.query(JobPosting).filter(JobPosting.review_status.is_(None)).count()

        return {
            "total": total_jobs,
            "keep": keep_count,
            "discard": discard_count,
            "review_later": review_later_count,
            "unreviewed": unreviewed_count,
        }
    finally:
        db.close()


def get_jobs(
    state_code: str | None,
    keyword: str,
    review_filter: str,
    timeline_filter: str,
    results_limit: int,
    sort_by: str,
):
    db = SessionLocal()
    try:
        query = (
            db.query(JobPosting, Portal.state_code, Portal.state_name)
            .join(Portal, JobPosting.portal_id == Portal.id)
        )

        if state_code and state_code != "All":
            query = query.filter(Portal.state_code == state_code)

        if keyword:
            like_value = f"%{keyword}%"
            query = query.filter(
                or_(
                    JobPosting.title.ilike(like_value),
                    JobPosting.agency.ilike(like_value),
                    JobPosting.location.ilike(like_value),
                    JobPosting.job_id.ilike(like_value),
                )
            )

        if review_filter == "Keep":
            query = query.filter(JobPosting.review_status == "keep")
        elif review_filter == "Discard":
            query = query.filter(JobPosting.review_status == "discard")
        elif review_filter == "Review later":
            query = query.filter(JobPosting.review_status == "review_later")
        elif review_filter == "Unreviewed":
            query = query.filter(JobPosting.review_status.is_(None))

        now = utc_now_naive()

        timeline_map = {
            "Last 1 hour": timedelta(hours=1),
            "Last 2 hours": timedelta(hours=2),
            "Last 3 hours": timedelta(hours=3),
            "Last 6 hours": timedelta(hours=6),
            "Last 12 hours": timedelta(hours=12),
            "Last 24 hours": timedelta(hours=24),
            "Last 7 days": timedelta(days=7),
            "Last 10 days": timedelta(days=10),
            "Last 30 days": timedelta(days=30),
        }

        if timeline_filter in timeline_map:
            cutoff = now - timeline_map[timeline_filter]
            query = query.filter(
                or_(
                    JobPosting.posting_date >= cutoff,
                    (
                        JobPosting.posting_date.is_(None)
                        & (JobPosting.first_seen_at >= cutoff)
                    ),
                )
            )

        if sort_by == "Newest posted":
            query = query.order_by(
                JobPosting.posting_date.desc().nullslast(),
                JobPosting.id.desc(),
            )
        elif sort_by == "Newest added":
            query = query.order_by(
                JobPosting.first_seen_at.desc().nullslast(),
                JobPosting.id.desc(),
            )
        else:
            query = query.order_by(
                JobPosting.closing_date.asc().nullslast(),
                JobPosting.id.desc(),
            )

        return query.limit(results_limit).all()
    finally:
        db.close()


def update_review_status(job_id: int, status: str | None):
    db = SessionLocal()
    try:
        job = db.query(JobPosting).filter(JobPosting.id == job_id).first()
        if job:
            job.review_status = status
            db.commit()
    finally:
        db.close()


states = get_states()
state_options = ["All"] + [code for code, _ in states]

col1, col2, col3, col4, col5, col6 = st.columns([1, 2, 1, 1, 1, 1])

with col1:
    selected_state = st.selectbox("State", options=state_options)

with col2:
    keyword = st.text_input("Search by title, agency, location, or job ID")

with col3:
    review_filter = st.selectbox(
        "Review status",
        options=["All", "Unreviewed", "Keep", "Discard", "Review later"],
    )

with col4:
    timeline_filter = st.selectbox(
        "Posted within",
        options=[
            "All",
            "Last 1 hour",
            "Last 2 hours",
            "Last 3 hours",
            "Last 6 hours",
            "Last 12 hours",
            "Last 24 hours",
            "Last 7 days",
            "Last 10 days",
            "Last 30 days",
        ],
    )

with col5:
    results_limit = st.selectbox("Jobs to show", [10, 25, 50, 100], index=1)

with col6:
    sort_by = st.selectbox(
        "Sort by",
        options=["Closing soon", "Newest posted", "Newest added"],
    )

summary = get_review_summary()
s1, s2, s3, s4, s5 = st.columns(5)
s1.metric("Total", summary["total"])
s2.metric("Keep", summary["keep"])
s3.metric("Discard", summary["discard"])
s4.metric("Review later", summary["review_later"])
s5.metric("Unreviewed", summary["unreviewed"])

jobs = get_jobs(
    selected_state,
    keyword,
    review_filter,
    timeline_filter,
    results_limit,
    sort_by,
)

st.write(f"Showing {len(jobs)} jobs")

if not jobs:
    st.warning("No jobs matched the current filters.")

for job, state_code, state_name in jobs:
    expander_title = f"{job.title} | {job.location or 'N/A'} | {job.job_id or 'N/A'}"

    with st.expander(expander_title):
        left, right = st.columns([4, 1])

        closing_date_display = (
            job.closing_date.strftime("%b %d, %Y %I:%M %p")
            if job.closing_date
            else "N/A"
        )

        posting_date_display = (
            job.posting_date.strftime("%b %d, %Y %I:%M %p")
            if job.posting_date
            else (
                f"Discovered {job.first_seen_at.strftime('%b %d, %Y %I:%M %p')}"
                if job.first_seen_at
                else "N/A"
            )
        )

        reference_time = job.posting_date or job.first_seen_at
        posted_ago_display = "N/A"
        if reference_time:
            delta = utc_now_naive() - reference_time
            total_hours = int(delta.total_seconds() // 3600)

            if total_hours < 1:
                posted_ago_display = "Posted less than 1 hour ago"
            elif total_hours < 24:
                posted_ago_display = f"Posted {total_hours} hours ago"
            else:
                total_days = total_hours // 24
                posted_ago_display = f"Posted {total_days} days ago"

        with left:
            info1, info2 = st.columns(2)

            with info1:
                st.write(f"**State:** {state_name} ({state_code})")
                st.write(f"**Agency:** {job.agency or 'N/A'}")
                st.write(f"**Location:** {job.location or 'N/A'}")

            with info2:
                st.write(f"**Job ID:** {job.job_id or 'N/A'}")
                st.write(f"**Posting Date:** {posting_date_display}")
                st.write(f"**Recency:** {posted_ago_display}")
                st.write(f"**Closing Date:** {closing_date_display}")
                st.write(f"**Review Status:** {job.review_status or 'unreviewed'}")

            st.markdown(f"[Open job posting]({job.source_url})")

        with right:
            action = st.selectbox(
                f"Set status for {job.id}",
                options=["unreviewed", "keep", "discard", "review_later"],
                index=(
                    ["unreviewed", "keep", "discard", "review_later"].index(job.review_status)
                    if job.review_status in ["keep", "discard", "review_later"]
                    else 0
                ),
                key=f"status_select_{job.id}",
            )

            current_status = job.review_status or "unreviewed"
            if current_status == "keep":
                st.success("Keep")
            elif current_status == "discard":
                st.error("Discard")
            elif current_status == "review_later":
                st.warning("Review later")
            else:
                st.info("Unreviewed")

            if st.button("Save", key=f"save_{job.id}"):
                new_status = None if action == "unreviewed" else action
                update_review_status(job.id, new_status)
                st.success(f"Updated job {job.job_id or job.id} to {action}")
                st.rerun()