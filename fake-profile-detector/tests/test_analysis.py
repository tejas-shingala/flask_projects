"""
Integration tests for profile analysis service.
"""

from src.schemas import ProfileInput, PlatformEnum, RiskLevelEnum, ImageReuseEnum
from src.analysis_service import analyze_profile


def test_analyze_genuine_profile():
    profile = ProfileInput(
        platform=PlatformEnum.INSTAGRAM,
        username="dev_rajesh",
        display_name="Rajesh Kumar",
        account_age_days=500,
        followers=2000,
        following=400,
        post_count=120,
        posts_last_30_days=4,
        bio_text="Backend Engineer building python services.",
        is_verified=False,
        has_profile_picture=True
    )

    result = analyze_profile(profile, save_to_db=False)

    assert result.risk_score <= 34.0
    assert result.classification == RiskLevelEnum.GENUINE
    assert result.confidence_score >= 0.70
    assert "Genuine" in result.summary


def test_analyze_likely_fake_profile():
    profile = ProfileInput(
        platform=PlatformEnum.X_TWITTER,
        username="binance_helpdesk_fake_9918",
        display_name="Binance Support",
        account_age_days=2,
        followers=5,
        following=4000,
        post_count=200,
        posts_last_30_days=200,
        bio_text="Official Binance help desk! DM private keys for refund.",
        is_verified=False,
        has_profile_picture=True,
        image_reuse_level=ImageReuseEnum.STRONG_MATCH,
        unrelated_image_account_count=6
    )

    result = analyze_profile(profile, save_to_db=False)

    assert result.risk_score >= 65.0
    assert result.classification == RiskLevelEnum.LIKELY_FAKE
    assert len(result.triggered_rules) > 0
    assert len(result.recommendations) > 0
