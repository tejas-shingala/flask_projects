"""
Unit tests for rule-based detection engine heuristics.
"""

from src.schemas import ProfileInput, PlatformEnum, ImageReuseEnum
from src.feature_engineering import extract_features
from src.rules_engine import evaluate_rules


def test_genuine_profile_rules():
    profile = ProfileInput(
        platform=PlatformEnum.LINKEDIN,
        username="ananya_sharma",
        display_name="Ananya Sharma",
        account_age_days=600,
        followers=1200,
        following=400,
        post_count=150,
        posts_last_30_days=5,
        bio_text="Senior Product Designer @ Tech Corp. Passionate about UX accessibility.",
        is_verified=True,
        has_external_link=True,
        has_profile_picture=True,
        image_reuse_level=ImageReuseEnum.NO_MATCH
    )

    fv = extract_features(profile)
    score, triggered, positives, category_scores = evaluate_rules(profile, fv)

    assert score <= 34.0
    assert len(positives) >= 2  # Verified + Established account
    assert any(p.rule_id == "P01_VERIFIED_ACCOUNT" for p in positives)


def test_suspicious_fake_profile_rules():
    profile = ProfileInput(
        platform=PlatformEnum.INSTAGRAM,
        username="free_crypto_bot_99837",
        display_name="Free Crypto Double",
        account_age_days=3,
        followers=10,
        following=3500,
        post_count=120,
        posts_last_30_days=120,
        bio_text="WhatsApp me for 100x crypto profits t.me/scamlink",
        is_verified=False,
        has_profile_picture=False,
        image_reuse_level=ImageReuseEnum.STRONG_MATCH,
        unrelated_image_account_count=5
    )

    fv = extract_features(profile)
    score, triggered, positives, category_scores = evaluate_rules(profile, fv)

    assert score >= 65.0
    assert len(triggered) >= 4
    rule_ids = [r.rule_id for r in triggered]
    assert "R01_VERY_NEW_ACCOUNT" in rule_ids
    assert "R04_EXTREME_FOLLOWING_RATIO" in rule_ids
    assert "R11_STRONG_IMAGE_REUSE" in rule_ids
