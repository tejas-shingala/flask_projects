"""
Unit tests for SQLite database operations and reporting workflow.
"""

import os
import pytest
from src.schemas import ProfileInput, PlatformEnum, ReportInput, ReportReasonEnum
from src.analysis_service import analyze_profile
from src.database import save_report, list_reports, get_report, init_db
from src.utils import generate_report_id


def test_report_id_format():
    rid = generate_report_id()
    assert rid.startswith("RPT-")
    assert len(rid) >= 12


def test_submit_and_retrieve_report(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_app.db")
    monkeypatch.setattr("src.database.DATABASE_PATH", test_db)
    
    init_db()

    report_in = ReportInput(
        platform=PlatformEnum.INSTAGRAM,
        profile_url="https://instagram.com/fake_scam_profile",
        username="fake_scam_profile",
        reason=ReportReasonEnum.SCAM,
        description="This profile asked for GPay money transfer promising 10x returns.",
        reporter_name="Security Analyst",
        reporter_email="analyst@example.com",
        user_consent=True
    )

    report_id = save_report(report_in)
    assert report_id.startswith("RPT-")

    # List reports
    records = list_reports()
    assert len(records) >= 1
    fetched = get_report(report_id)

    assert fetched is not None
    assert fetched.username == "fake_scam_profile"
    assert fetched.reason == ReportReasonEnum.SCAM.value
    assert fetched.status == "Submitted"
