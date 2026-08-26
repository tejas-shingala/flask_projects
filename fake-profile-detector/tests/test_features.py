"""
Unit tests for feature engineering calculation functions.
"""

import pytest
from src.schemas import ProfileInput, PlatformEnum, ImageReuseEnum
from src.feature_engineering import extract_features


def test_feature_extraction_normal_profile():
    profile = ProfileInput(
        platform=PlatformEnum.INSTAGRAM,
        profile_url="https://instagram.com/johndoe",
        username="johndoe123",
        display_name="John Doe",
        account_age_days=100,
        followers=500,
        following=250,
        post_count=50,
        posts_last_30_days=10,
        bio_text="Software engineer interested in AI and open source.",
        is_verified=False,
        has_external_link=True,
        has_profile_picture=True,
        image_reuse_level=ImageReuseEnum.NO_MATCH
    )

    fv = extract_features(profile)

    assert fv.account_age_days == 100
    assert fv.follower_count == 500
    assert fv.following_count == 250
    assert fv.follower_following_ratio == 2.0
    assert fv.following_to_follower_ratio == 0.5
    assert fv.posting_frequency_daily == pytest.approx(10 / 30.0, abs=0.01)
    assert fv.bio_has_contact_terms is False
    assert fv.bio_has_promotional_terms is False
    assert fv.username_digit_count == 3
    assert fv.has_profile_picture is True
    assert fv.data_completeness_score > 0.8


def test_zero_followers_and_following_safety():
    """Verify zero denominators are handled safely without DivisionByZero exceptions."""
    profile = ProfileInput(
        platform=PlatformEnum.OTHER,
        username="zeroprofile",
        followers=0,
        following=0,
        account_age_days=0,
        post_count=0,
        posts_last_30_days=0
    )

    fv = extract_features(profile)

    assert fv.follower_following_ratio >= 0.0
    assert fv.following_to_follower_ratio >= 0.0
    assert fv.posting_frequency_daily == 0.0


def test_bio_keywords_and_emojis():
    profile = ProfileInput(
        platform=PlatformEnum.INSTAGRAM,
        username="crypto_scam_bot",
        bio_text="DM for 100x crypto investment! WhatsApp me now! 🚀🔥💰⚡🎉🎈🎁💎",
        has_profile_picture=True
    )

    fv = extract_features(profile)

    assert fv.bio_has_contact_terms is True
    assert fv.bio_has_promotional_terms is True
    assert fv.bio_has_excessive_emojis is True
