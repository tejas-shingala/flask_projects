"""
Database layer using SQLite for local persistent storage of analysis history and reports.
Uses parameterized queries to prevent SQL injection vulnerabilities.
"""

import json
import sqlite3
from typing import List, Optional, Dict, Any
from pathlib import Path

from src.config import DATABASE_PATH
from src.schemas import AnalysisResult, ReportInput, ReportRecord
from src.utils import get_utc_now_iso, generate_report_id, sanitize_text


def get_db_connection() -> sqlite3.Connection:
    """Establish connection to local SQLite database with row factory enabled."""
    db_file = Path(DATABASE_PATH)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initialize database tables for profile analyses and submitted incident reports."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Table: profiles (Stores profile analysis logs)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT NOT NULL,
            profile_url TEXT,
            username TEXT NOT NULL,
            display_name TEXT,
            analyzed_at TEXT NOT NULL,
            score REAL NOT NULL,
            classification TEXT NOT NULL,
            result_json TEXT NOT NULL
        )
    """)

    # Table: reports (Stores user-submitted incident reports)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_id TEXT UNIQUE NOT NULL,
            platform TEXT NOT NULL,
            profile_url TEXT,
            username TEXT NOT NULL,
            reason TEXT NOT NULL,
            description TEXT NOT NULL,
            reporter_name TEXT,
            reporter_email TEXT,
            evidence_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Submitted',
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_analysis(result: AnalysisResult) -> int:
    """
    Save profile analysis result snapshot to the SQLite profiles table.
    Returns the newly inserted row ID.
    """
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO profiles (
            platform, profile_url, username, display_name,
            analyzed_at, score, classification, result_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        result.input_profile.platform.value,
        result.input_profile.profile_url,
        sanitize_text(result.input_profile.username),
        sanitize_text(result.input_profile.display_name),
        result.analyzed_at_utc,
        result.risk_score,
        result.classification.value,
        json.dumps(result.model_dump(), default=str)
    ))

    row_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return row_id


def save_report(report_input: ReportInput, evidence_snapshot: Optional[Dict[str, Any]] = None) -> str:
    """
    Save a fake profile report to local SQLite database with unique Report ID.
    Returns the unique report ID string (e.g. RPT-2026-XXXXX).
    """
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    report_id = generate_report_id()
    created_at = get_utc_now_iso()
    
    evidence_data = evidence_snapshot or report_input.evidence_snapshot or {}

    cursor.execute("""
        INSERT INTO reports (
            report_id, platform, profile_url, username, reason,
            description, reporter_name, reporter_email, evidence_json, status, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        report_id,
        report_input.platform.value,
        report_input.profile_url,
        sanitize_text(report_input.username),
        report_input.reason.value,
        sanitize_text(report_input.description),
        sanitize_text(report_input.reporter_name or ""),
        sanitize_text(report_input.reporter_email or ""),
        json.dumps(evidence_data, default=str),
        "Submitted",
        created_at
    ))

    conn.commit()
    conn.close()
    return report_id


def list_reports(
    platform_filter: Optional[str] = None,
    reason_filter: Optional[str] = None,
    status_filter: Optional[str] = None
) -> List[ReportRecord]:
    """
    Retrieve stored reports with optional filtering by platform, reason, and status.
    """
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM reports WHERE 1=1"
    params = []

    if platform_filter and platform_filter != "All":
        query += " AND platform = ?"
        params.append(platform_filter)

    if reason_filter and reason_filter != "All":
        query += " AND reason = ?"
        params.append(reason_filter)

    if status_filter and status_filter != "All":
        query += " AND status = ?"
        params.append(status_filter)

    query += " ORDER BY id DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    records = []
    for row in rows:
        records.append(ReportRecord(
            id=row["id"],
            report_id=row["report_id"],
            platform=row["platform"],
            profile_url=row["profile_url"] or "",
            username=row["username"],
            reason=row["reason"],
            description=row["description"],
            reporter_name=row["reporter_name"] or "",
            reporter_email=row["reporter_email"] or "",
            evidence_json=row["evidence_json"],
            status=row["status"],
            created_at_utc=row["created_at"]
        ))
    return records


def get_report(report_id: str) -> Optional[ReportRecord]:
    """Retrieve a single report record by its unique Report ID."""
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM reports WHERE report_id = ?", (report_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    return ReportRecord(
        id=row["id"],
        report_id=row["report_id"],
        platform=row["platform"],
        profile_url=row["profile_url"] or "",
        username=row["username"],
        reason=row["reason"],
        description=row["description"],
        reporter_name=row["reporter_name"] or "",
        reporter_email=row["reporter_email"] or "",
        evidence_json=row["evidence_json"],
        status=row["status"],
        created_at_utc=row["created_at"]
    )


def update_report_status(report_id: str, new_status: str) -> bool:
    """Update the status of a report (Submitted, Under Review, Resolved)."""
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("UPDATE reports SET status = ? WHERE report_id = ?", (new_status, report_id))
    affected = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return affected


def get_reports_count() -> int:
    """Get total count of submitted incident reports."""
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM reports")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def get_analyses_count() -> int:
    """Get total count of profile risk analyses logged in database."""
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM profiles")
    count = cursor.fetchone()[0]
    conn.close()
    return count
