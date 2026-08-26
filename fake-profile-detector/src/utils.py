"""
Utility functions for text sanitization, string comparison, timestamping, and ID generation.
"""

import re
import html
import random
import string
import unicodedata
from datetime import datetime, timezone
from difflib import SequenceMatcher


def sanitize_text(text: str) -> str:
    """
    Sanitize text input by unescaping HTML entities, removing script tags,
    and stripping raw HTML elements to prevent XSS vulnerabilities.
    """
    if not text:
        return ""
    # Convert HTML entities
    cleaned = html.unescape(text)
    # Remove script or style tags and their contents
    cleaned = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', cleaned, flags=re.IGNORECASE | re.DOTALL)
    # Strip HTML tags
    cleaned = re.sub(r'<[^>]*>', '', cleaned)
    return cleaned.strip()


def calculate_similarity(str1: str, str2: str) -> float:
    """
    Calculate similarity ratio (0.0 to 1.0) between two string identifiers.
    Normalizes by lowercasing and removing non-alphanumeric characters.
    """
    if not str1 or not str2:
        return 0.0
    
    # Normalize strings (remove accents, lowercase, retain alphanumeric)
    norm1 = re.sub(r'[^a-z0-9]', '', str1.lower())
    norm2 = re.sub(r'[^a-z0-9]', '', str2.lower())
    
    if not norm1 or not norm2:
        return 0.0
    
    return SequenceMatcher(None, norm1, norm2).ratio()


def count_emojis(text: str) -> int:
    """
    Count unicode emoji characters present in a text string.
    """
    if not text:
        return 0
    
    count = 0
    for char in text:
        # Unicode categories for symbols/other and surrogate pairs
        cat = unicodedata.category(char)
        if cat in ('So', 'Symbol, Other') or ord(char) > 0x1F600:
            count += 1
    return count


def get_utc_now_iso() -> str:
    """
    Get current timestamp formatted in ISO 8601 UTC string.
    """
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_report_id() -> str:
    """
    Generate a unique, human-readable report ID string (e.g., RPT-2026-A8K92).
    """
    year = datetime.now(timezone.utc).year
    random_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return f"RPT-{year}-{random_code}"


def validate_url_format(url: str) -> bool:
    """
    Safely validate if a string conforms to URL format without making network calls.
    """
    if not url:
        return True  # Optional URL field
    pattern = re.compile(
        r'^(https?://)?'  # http:// or https://
        r'([a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}'  # domain
        r'(:\d+)?(/.*)?$', re.IGNORECASE
    )
    return bool(pattern.match(url))
