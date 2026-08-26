"""
Script to generate publication-grade PDF documentation for TEZ SHIELD System Flow.
"""

import sys
import os
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

# Output PDF path
PDF_OUTPUT_PATH = Path(r"d:\MSC-CS\hackathon\tejspace ai\fake-profile-detector\TEZ_SHIELD_System_Flow_Documentation.pdf")


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and render page numbers and running footers."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#718096"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 11 * inch - 36, "TEZ SHIELD | System Flow & Technical Specification")
            self.setStrokeColor(colors.HexColor("#E2E8F0"))
            self.setLineWidth(0.5)
            self.line(54, 11 * inch - 42, 8.5 * inch - 54, 11 * inch - 42)

        # Footer
        footer_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 54, 36, footer_text)
        self.drawString(54, 36, "CONFIDENTIAL - TEZ SHIELD (SIH1364) TECHNICAL DOCUMENTATION")
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.5)
        self.line(54, 48, 8.5 * inch - 54, 48)
        self.restoreState()


def build_pdf():
    doc = SimpleDocTemplate(
        str(PDF_OUTPUT_PATH),
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom Color Palette
    primary_color = colors.HexColor("#0B132B")
    accent_blue = colors.HexColor("#0077B6")
    cyan_glow = colors.HexColor("#0096C7")
    text_dark = colors.HexColor("#1A202C")
    card_bg = colors.HexColor("#F8FAFC")

    # Custom Typography Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=primary_color,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=accent_blue,
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=primary_color,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=accent_blue,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=text_dark,
        spaceAfter=8
    )

    bullet_style = ParagraphStyle(
        'DocBullet',
        parent=body_style,
        leftIndent=15,
        spaceAfter=4
    )

    code_style = ParagraphStyle(
        'DocCode',
        parent=body_style,
        fontName='Courier',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#2D3748")
    )

    story = []

    # Title Banner
    story.append(Paragraph("🛡️ TEZ SHIELD", title_style))
    story.append(Paragraph("AI-BASED FAKE PROFILE DETECTION & REPORTING SYSTEM (SIH1364)", subtitle_style))
    story.append(Paragraph("<b>Document Type:</b> System Flow & Architecture Specification", body_style))
    story.append(Paragraph("<b>Target Domain:</b> Cyber Crime Mitigation & Social Media Threat Analysis", body_style))
    story.append(HRFlowable(width="100%", thickness=2, color=accent_blue, spaceBefore=10, spaceAfter=15))

    # Executive Summary
    story.append(Paragraph("1. Executive Summary", h1_style))
    story.append(Paragraph(
        "<b>TEZ SHIELD</b> is a self-contained, transparent cybersecurity decision-support web application designed to evaluate suspicious social media profiles, compute explainable risk scores (0–100 scale), classify profiles into Genuine, Suspicious, or Likely Fake categories, and log evidence-backed incident reports locally.",
        body_style
    ))
    story.append(Paragraph(
        "The system operates with <b>zero platform scraping</b>, <b>no automated platform logins</b>, and <b>no violation of platform Terms of Service</b>. It relies on a hybrid risk scoring engine combining a 70% transparent rules engine with a 30% Random Forest machine learning classifier.",
        body_style
    ))

    # System Flow Architecture Table Diagram
    story.append(Paragraph("2. End-to-End System Flow", h1_style))
    story.append(Paragraph("The system processes input profiles through a multi-stage sequential pipeline:", body_style))

    flow_data = [
        [Paragraph("<b>Stage</b>", body_style), Paragraph("<b>Component</b>", body_style), Paragraph("<b>Description & Operations</b>", body_style)],
        
        [
            Paragraph("<b>Stage 1</b>", body_style),
            Paragraph("<b>Input Ingestion & Parsing</b>", h2_style),
            Paragraph("Accepts profile metadata via 3 input modes: Manual Form, JSON Payload, or Screenshot Image OCR text extraction.", body_style)
        ],
        [
            Paragraph("<b>Stage 2</b>", body_style),
            Paragraph("<b>Feature Engineering</b>", h2_style),
            Paragraph("Extracts 20+ quantitative features (following ratio, account age, spambot daily frequency, bio terms, Levenshtein name similarity, photo reuse level). Zero-division safe.", body_style)
        ],
        [
            Paragraph("<b>Stage 3A</b>", body_style),
            Paragraph("<b>70% Rules Engine</b>", h2_style),
            Paragraph("Evaluates 16 heuristic rules across 5 indicator categories. Generates human-readable explanations, severity levels, and positive authenticity boosts.", body_style)
        ],
        [
            Paragraph("<b>Stage 3B</b>", body_style),
            Paragraph("<b>30% ML Model Classifier</b>", h2_style),
            Paragraph("ColumnTransformer + StandardScaler + OneHotEncoder + RandomForestClassifier. Predicts fake profile probability (0.0 to 1.0).", body_style)
        ],
        [
            Paragraph("<b>Stage 4</b>", body_style),
            Paragraph("<b>Hybrid Risk Scoring & Evidence Synthesis</b>", h2_style),
            Paragraph("Combines 70% Rules Score + 30% ML Score into normalized 0–100 scale. Assigns classification: Genuine (0-34), Suspicious (35-64), Likely Fake (65-100).", body_style)
        ],
        [
            Paragraph("<b>Stage 5</b>", body_style),
            Paragraph("<b>Local SQLite Incident Reporting</b>", h2_style),
            Paragraph("Pre-fills report form with evidence snapshot. Stores record in SQLite with unique report ID (e.g., RPT-2026-X8K92) and supports CSV/JSON exports.", body_style)
        ]
    ]

    flow_table = Table(flow_data, colWidths=[1.1 * inch, 2.1 * inch, 3.8 * inch])
    flow_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#EDF2F7")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(flow_table)
    story.append(Spacer(1, 15))

    # Detailed Stage Deep Dive
    story.append(Paragraph("3. Core Technical Components Deep Dive", h1_style))

    story.append(Paragraph("3.1 Feature Engineering (`src/feature_engineering.py`)", h2_style))
    story.append(Paragraph("Extracts quantitative indicators while preventing division-by-zero crashes:", body_style))
    story.append(Paragraph("• <b>Account Age:</b> Measured in days since creation.", bullet_style))
    story.append(Paragraph("• <b>Follower/Following Ratio:</b> Followers / (Following + 1e-5). Flags mass automated follow-harvesting (>20x ratio).", bullet_style))
    story.append(Paragraph("• <b>Posting Frequency:</b> Posts in last 30 days / 30.0. Flags automated spambot flooding.", bullet_style))
    story.append(Paragraph("• <b>Bio Text Analysis:</b> Regex pattern matching for financial scam terms (crypto, WhatsApp redirects, giveaway claims).", bullet_style))
    story.append(Paragraph("• <b>Username Structure:</b> Calculates digit ratio and flags random digit strings.", bullet_style))
    story.append(Paragraph("• <b>Display Name Similarity:</b> Normalized Levenshtein distance between display name and handle.", bullet_style))

    story.append(Paragraph("3.2 Rule-Based Risk Engine (`src/rules_engine.py`)", h2_style))
    story.append(Paragraph("Evaluates 16 deterministic heuristics categorized into 5 risk domains:", body_style))
    
    rule_cat_data = [
        [Paragraph("<b>Category</b>", body_style), Paragraph("<b>Sample Trigger Heuristics</b>", body_style), Paragraph("<b>Severity & Impact</b>", body_style)],
        [Paragraph("Account Metadata", body_style), Paragraph("Account age < 7 days; excessive username digits", body_style), Paragraph("High Risk (+22 pts)", body_style)],
        [Paragraph("Network Signals", body_style), Paragraph("Following-to-follower ratio > 20x; low followers", body_style), Paragraph("High Risk (+24 pts)", body_style)],
        [Paragraph("Activity Signals", body_style), Paragraph("Daily post frequency > 15 posts/day on young account", body_style), Paragraph("High Risk (+20 pts)", body_style)],
        [Paragraph("Bio / Text Signals", body_style), Paragraph("High-risk money/scam terms in bio; generic bio text", body_style), Paragraph("High Risk (+18 pts)", body_style)],
        [Paragraph("Image Verification", body_style), Paragraph("Missing avatar; reverse-image reuse across multiple handles", body_style), Paragraph("High Risk (+25 pts)", body_style)],
        [Paragraph("Positive Signals", body_style), Paragraph("Platform verified badge; established long-term history (>180d)", body_style), Paragraph("Positive Boost (-25 pts)", body_style)]
    ]
    rule_table = Table(rule_cat_data, colWidths=[1.8 * inch, 3.4 * inch, 1.8 * inch])
    rule_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#EDF2F7")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(rule_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("3.3 Machine Learning Baseline Classifier (`src/ml_model.py`)", h2_style))
    story.append(Paragraph("Constructed using a scikit-learn pipeline featuring ColumnTransformer (StandardScaler for numeric features + OneHotEncoder for categorical features) and a RandomForestClassifier trained on synthetic profile data. Automatic fallback to 100% rules-only mode ensures zero crashes if ML artifacts are unconfigured.", body_style))

    story.append(Paragraph("3.4 Local SQLite Storage & Incident Reporting (`src/database.py`)", h2_style))
    story.append(Paragraph("Stores analysis history and user incident reports in local SQLite databases (`data/fake_profiles.db`). Uses parameterized SQL queries to prevent SQL injection and generates unique reference IDs (e.g., `RPT-2026-X8K92`).", body_style))

    # Risk Boundaries Summary
    story.append(Paragraph("4. Risk Boundaries & Classification", h1_style))
    risk_boundary_data = [
        [Paragraph("<b>Risk Score Range</b>", body_style), Paragraph("<b>Classification Badge</b>", body_style), Paragraph("<b>Recommended User Action</b>", body_style)],
        [Paragraph("<b>0 – 34</b>", body_style), Paragraph("<font color='#28A745'><b>🟢 Genuine</b></font>", body_style), Paragraph("Low risk profile. Standard interaction permissible.", body_style)],
        [Paragraph("<b>35 – 64</b>", body_style), Paragraph("<font color='#FFC107'><b>🟡 Suspicious</b></font>", body_style), Paragraph("Moderate risk. Exercise caution; verify links.", body_style)],
        [Paragraph("<b>65 – 100</b>", body_style), Paragraph("<font color='#DC3545'><b>🔴 Likely Fake</b></font>", body_style), Paragraph("High risk imposter/bot. Block and file incident report.", body_style)]
    ]
    risk_table = Table(risk_boundary_data, colWidths=[1.8 * inch, 1.8 * inch, 3.4 * inch])
    risk_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#EDF2F7")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(risk_table)
    story.append(Spacer(1, 15))

    # Ethical and Security Statement
    story.append(Paragraph("5. Privacy, Ethics & Security Statement", h1_style))
    story.append(Paragraph("• <b>Zero Platform Scraping:</b> Operates purely on user-provided profile metadata or screenshot OCR, strictly preventing Terms of Service violations.", bullet_style))
    story.append(Paragraph("• <b>Exclusion of Protected Characteristics:</b> Race, religion, caste, gender, disability, and nationality are strictly excluded from all algorithms.", bullet_style))
    story.append(Paragraph("• <b>Input Sanitization:</b> All input text strings are sanitized to prevent Cross-Site Scripting (XSS).", bullet_style))
    story.append(Paragraph("• <b>Parameterized Queries:</b> All database interactions use parameterized SQL statements to eliminate SQL injection risks.", bullet_style))

    # Build document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully generated at: {PDF_OUTPUT_PATH}")


if __name__ == "__main__":
    build_pdf()
