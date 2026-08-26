"""
Unit tests for user authentication module.
"""

from src.auth import check_credentials, DEFAULT_USERNAME, DEFAULT_PASSWORD


def test_valid_credentials():
    assert check_credentials("tejas", "tejas123") is True
    assert check_credentials(DEFAULT_USERNAME, DEFAULT_PASSWORD) is True


def test_valid_credentials_with_whitespace():
    assert check_credentials("  tejas  ", "  tejas123  ") is True


def test_invalid_username():
    assert check_credentials("admin", "tejas123") is False
    assert check_credentials("Tejas", "tejas123") is False  # Case sensitive check


def test_invalid_password():
    assert check_credentials("tejas", "wrongpassword") is False
    assert check_credentials("tejas", "Tejas123") is False


def test_empty_or_none_credentials():
    assert check_credentials("", "tejas123") is False
    assert check_credentials("tejas", "") is False
    assert check_credentials("", "") is False
    assert check_credentials(None, None) is False
