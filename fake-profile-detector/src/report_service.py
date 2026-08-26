"""
Report Service handling local incident report submission, validation, retrieval, and CSV/JSON exports.
"""

import json
import csv
import io
from typing import List, Dict, Any, Tuple, Optional

from src.schemas import ReportInput, ReportRecord
from src.database import save_report, list_reports, get_report, update_report_status


def submit_report(report_input: ReportInput) -> Tuple[bool, str, str]:
    """
    Validate and save user-submitted incident report into local SQLite database.
    Returns (success: bool, report_id_or_error: str, message: str).
    """
    try:
        report_id = save_report(report_input)
        return True, report_id, f"Report successfully submitted with Reference ID: {report_id}"
    except Exception as e:
        return False, "", f"Failed to submit report: {str(e)}"


def get_all_reports(
    platform_filter: Optional[str] = None,
    reason_filter: Optional[str] = None,
    status_filter: Optional[str] = None
) -> List[ReportRecord]:
    """Retrieve filtered list of incident report records from local database."""
    return list_reports(platform_filter, reason_filter, status_filter)


def export_reports_csv(reports: List[ReportRecord]) -> str:
    """Generate CSV formatted string from report records."""
    output = io.StringIO()
    writer = csv.writer(output)

    # Header row
    writer.writerow([
        "Report ID", "Created At (UTC)", "Platform", "Username",
        "Profile URL", "Reason", "Status", "Reporter Name", "Description"
    ])

    for r in reports:
        writer.writerow([
            r.report_id,
            r.created_at_utc,
            r.platform,
            r.username,
            r.profile_url,
            r.reason,
            r.status,
            r.reporter_name,
            r.description.replace("\n", " ")
        ])

    return output.getvalue()


def export_reports_json(reports: List[ReportRecord]) -> str:
    """Generate pretty-printed JSON formatted string from report records."""
    data = [r.model_dump() for r in reports]
    return json.dumps(data, indent=2)
