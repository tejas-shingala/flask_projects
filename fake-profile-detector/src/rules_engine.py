"""
Rule-Based Detection Engine for explainable fake profile risk scoring.
Evaluates deterministic rule heuristics and returns human-readable evidence findings.
"""

from typing import List, Dict, Tuple
from src.config import RULE_THRESHOLDS
from src.schemas import ProfileInput, FeatureVector, RuleFinding, SeverityEnum, CategoryScore


def evaluate_rules(profile: ProfileInput, features: FeatureVector) -> Tuple[float, List[RuleFinding], List[RuleFinding], Dict[str, CategoryScore]]:
    """
    Evaluate all risk rules and positive signals against the feature vector.

    Returns:
        - normalized_score (float, 0 to 100)
        - triggered_rules (List[RuleFinding]): Negative risk indicators
        - positive_signals (List[RuleFinding]): Positive authenticity indicators
        - category_scores (Dict[str, CategoryScore]): Score breakdown by category
    """
    triggered_rules: List[RuleFinding] = []
    positive_signals: List[RuleFinding] = []

    # Category tracking
    categories = [
        "Account Metadata",
        "Network Signals",
        "Activity Signals",
        "Bio/Text Signals",
        "Image Verification Signals"
    ]
    cat_deltas: Dict[str, float] = {cat: 0.0 for cat in categories}
    cat_max: Dict[str, float] = {
        "Account Metadata": 30.0,
        "Network Signals": 30.0,
        "Activity Signals": 25.0,
        "Bio/Text Signals": 25.0,
        "Image Verification Signals": 35.0
    }

    # ---------------------------------------------------------
    # 1. ACCOUNT METADATA RULES
    # ---------------------------------------------------------

    # R01: Extremely New Account (< 7 days)
    if features.account_age_days < RULE_THRESHOLDS["VERY_NEW_ACCOUNT_DAYS"]:
        finding = RuleFinding(
            rule_id="R01_VERY_NEW_ACCOUNT",
            title="Extremely New Account Creation",
            category="Account Metadata",
            severity=SeverityEnum.HIGH,
            triggered=True,
            score_delta=22.0,
            explanation=f"Account was created only {features.account_age_days} day(s) ago. Newly created accounts are disproportionately associated with spam and impersonation.",
            recommendation="Treat early interactions with caution and verify identity via official channels."
        )
        triggered_rules.append(finding)
        cat_deltas["Account Metadata"] += finding.score_delta

    # R02: New Account (< 30 days)
    elif features.account_age_days < RULE_THRESHOLDS["NEW_ACCOUNT_DAYS"]:
        finding = RuleFinding(
            rule_id="R02_NEW_ACCOUNT",
            title="Recently Created Account",
            category="Account Metadata",
            severity=SeverityEnum.MEDIUM,
            triggered=True,
            score_delta=12.0,
            explanation=f"Account age is {features.account_age_days} days (< 30 days). Recent creation elevates baseline risk.",
            recommendation="Confirm secondary contact details before engaging in transactions."
        )
        triggered_rules.append(finding)
        cat_deltas["Account Metadata"] += finding.score_delta

    # R09: Username with Many Digits
    if features.username_has_many_digits:
        finding = RuleFinding(
            rule_id="R09_USERNAME_RANDOM_DIGITS",
            title="Excessive Digits in Username",
            category="Account Metadata",
            severity=SeverityEnum.MEDIUM,
            triggered=True,
            score_delta=10.0,
            explanation=f"Username '{profile.username}' contains {features.username_digit_count} digits ({features.username_digit_ratio * 100:.0f}% of characters), indicative of auto-generated bot accounts.",
            recommendation="Check if username matches official handles on other platform listings."
        )
        triggered_rules.append(finding)
        cat_deltas["Account Metadata"] += finding.score_delta

    # P01: Verified Status (Positive Signal)
    if features.is_verified:
        finding = RuleFinding(
            rule_id="P01_VERIFIED_ACCOUNT",
            title="Platform Verified Badge",
            category="Account Metadata",
            severity=SeverityEnum.POSITIVE,
            triggered=True,
            score_delta=-25.0,
            explanation="Account holds a verified badge on the platform, indicating identity verification. Note: Verified status reduces risk but is not an absolute guarantee against compromise.",
            recommendation="Verified badge provides higher trust, but remain alert for unusual direct messages."
        )
        positive_signals.append(finding)
        cat_deltas["Account Metadata"] += finding.score_delta

    # P02: Established Long-term Account (Positive Signal)
    if features.account_age_days >= RULE_THRESHOLDS["ESTABLISHED_ACCOUNT_DAYS"]:
        finding = RuleFinding(
            rule_id="P02_ESTABLISHED_ACCOUNT",
            title="Established Account History",
            category="Account Metadata",
            severity=SeverityEnum.POSITIVE,
            triggered=True,
            score_delta=-15.0,
            explanation=f"Account has been active for {features.account_age_days} days (> 6 months), establishing historical continuity.",
            recommendation="Long-standing history supports genuine profile probability."
        )
        positive_signals.append(finding)
        cat_deltas["Account Metadata"] += finding.score_delta

    # ---------------------------------------------------------
    # 2. NETWORK & FOLLOWER SIGNALS
    # ---------------------------------------------------------

    # R04: Extreme Following to Follower Ratio (> 20x)
    if features.following_to_follower_ratio >= RULE_THRESHOLDS["EXTREME_FOLLOWING_TO_FOLLOWER_RATIO"]:
        finding = RuleFinding(
            rule_id="R04_EXTREME_FOLLOWING_RATIO",
            title="Extreme Following-to-Follower Imbalance",
            category="Network Signals",
            severity=SeverityEnum.HIGH,
            triggered=True,
            score_delta=24.0,
            explanation=f"Profile follows {features.following_count} accounts while having only {features.follower_count} followers (Ratio: {features.following_to_follower_ratio:.1f}x). Pattern indicates mass automated follow-harvesting.",
            recommendation="Be wary of unsolicited follow requests or direct messages from mass-following accounts."
        )
        triggered_rules.append(finding)
        cat_deltas["Network Signals"] += finding.score_delta

    # R03: High Following to Follower Ratio (> 5x)
    elif features.following_to_follower_ratio >= RULE_THRESHOLDS["HIGH_FOLLOWING_TO_FOLLOWER_RATIO"]:
        finding = RuleFinding(
            rule_id="R03_HIGH_FOLLOWING_RATIO",
            title="High Following Ratio",
            category="Network Signals",
            severity=SeverityEnum.MEDIUM,
            triggered=True,
            score_delta=14.0,
            explanation=f"Profile follows significantly more accounts ({features.following_count}) than follow back ({features.follower_count}).",
            recommendation="Inspect mutual connections and follower quality."
        )
        triggered_rules.append(finding)
        cat_deltas["Network Signals"] += finding.score_delta

    # P03: Healthy Organic Follower Ratio
    if features.follower_following_ratio >= 1.0 and features.follower_count > 50:
        finding = RuleFinding(
            rule_id="P03_ORGANIC_FOLLOWER_RATIO",
            title="Healthy Follower Growth Ratio",
            category="Network Signals",
            severity=SeverityEnum.POSITIVE,
            triggered=True,
            score_delta=-10.0,
            explanation=f"Profile exhibits balanced organic follower metrics ({features.follower_count} followers vs {features.following_count} following).",
            recommendation="Organic reach supports community authenticity."
        )
        positive_signals.append(finding)
        cat_deltas["Network Signals"] += finding.score_delta

    # ---------------------------------------------------------
    # 3. ACTIVITY SIGNALS
    # ---------------------------------------------------------

    # R06: High Posting Frequency on Young Account
    if features.posting_frequency_daily >= 15.0 and features.account_age_days <= 30:
        finding = RuleFinding(
            rule_id="R06_HIGH_POSTING_YOUNG_ACCOUNT",
            title="Aggressive Automated Posting on New Account",
            category="Activity Signals",
            severity=SeverityEnum.HIGH,
            triggered=True,
            score_delta=20.0,
            explanation=f"Account is posting at an aggressive rate of {features.posting_frequency_daily:.1f} posts/day despite being only {features.account_age_days} days old. Strong indicator of content scraping or bot activity.",
            recommendation="Examine post content for repetitive spam or automated links."
        )
        triggered_rules.append(finding)
        cat_deltas["Activity Signals"] += finding.score_delta

    # R05: Low Followers with High Post Volume
    if features.follower_count < RULE_THRESHOLDS["VERY_LOW_FOLLOWERS"] and features.post_count > 50:
        finding = RuleFinding(
            rule_id="R05_LOW_FOLLOWERS_HIGH_POSTS",
            title="High Post Volume with Low Follower Engagement",
            category="Activity Signals",
            severity=SeverityEnum.MEDIUM,
            triggered=True,
            score_delta=10.0,
            explanation=f"Profile has published {features.post_count} posts but accumulated under {features.follower_count} followers. Disconnect suggests low organic community reception.",
            recommendation="Review posts to check for repetitive spam or automated content."
        )
        triggered_rules.append(finding)
        cat_deltas["Activity Signals"] += finding.score_delta

    # ---------------------------------------------------------
    # 4. BIO / TEXT SIGNALS
    # ---------------------------------------------------------

    # R08: Money / Scam / Urgent Contact Keywords in Bio
    if features.bio_has_contact_terms or features.bio_has_promotional_terms:
        finding = RuleFinding(
            rule_id="R08_CONTACT_MONEY_BIO",
            title="High-Risk Contact or Financial Keywords in Bio",
            category="Bio/Text Signals",
            severity=SeverityEnum.HIGH,
            triggered=True,
            score_delta=18.0,
            explanation="Profile bio contains high-risk solicitation phrases (e.g. WhatsApp redirect, crypto investment, or giveaway claims). Common in romance scams and fake recruiters.",
            recommendation="Never transfer funds or communicate off-platform based on bio contact links."
        )
        triggered_rules.append(finding)
        cat_deltas["Bio/Text Signals"] += finding.score_delta

    # R07: Generic / Missing Bio
    if features.bio_is_generic:
        finding = RuleFinding(
            rule_id="R07_GENERIC_BIO",
            title="Minimal or Generic Profile Bio",
            category="Bio/Text Signals",
            severity=SeverityEnum.MEDIUM,
            triggered=True,
            score_delta=8.0,
            explanation="Bio text is missing or consists of generic template phrases.",
            recommendation="Check if account provides legitimate contextual background or external portfolio."
        )
        triggered_rules.append(finding)
        cat_deltas["Bio/Text Signals"] += finding.score_delta

    # ---------------------------------------------------------
    # 5. IMAGE VERIFICATION SIGNALS
    # ---------------------------------------------------------

    # R10: Missing Profile Picture
    if not features.has_profile_picture:
        finding = RuleFinding(
            rule_id="R10_MISSING_PROFILE_PIC",
            title="Default / Missing Profile Avatar",
            category="Image Verification Signals",
            severity=SeverityEnum.MEDIUM,
            triggered=True,
            score_delta=15.0,
            explanation="Profile relies on default avatar or blank image, frequently observed in disposable spam accounts.",
            recommendation="Request profile picture verification or cross-reference secondary channels."
        )
        triggered_rules.append(finding)
        cat_deltas["Image Verification Signals"] += finding.score_delta

    # R11: Strong Reverse Image Reuse Match
    if features.image_reuse_level == "Strong match":
        finding = RuleFinding(
            rule_id="R11_STRONG_IMAGE_REUSE",
            title="Strong Reverse-Image Match Detected",
            category="Image Verification Signals",
            severity=SeverityEnum.HIGH,
            triggered=True,
            score_delta=25.0,
            explanation="Profile picture matches stock photography, public figure images, or known duplicate assets.",
            recommendation="Impersonation risk is high. Do not share personal or confidential information."
        )
        triggered_rules.append(finding)
        cat_deltas["Image Verification Signals"] += finding.score_delta

    # R12: Possible Image Match
    elif features.image_reuse_level == "Possible match":
        finding = RuleFinding(
            rule_id="R12_POSSIBLE_IMAGE_REUSE",
            title="Possible Image Similarity Match",
            category="Image Verification Signals",
            severity=SeverityEnum.MEDIUM,
            triggered=True,
            score_delta=12.0,
            explanation="Profile avatar displays partial visual similarity to existing online image assets.",
            recommendation="Perform additional visual inspection of avatar image."
        )
        triggered_rules.append(finding)
        cat_deltas["Image Verification Signals"] += finding.score_delta

    # R13: Multiple Unrelated Accounts Using Same Image
    if features.unrelated_image_account_count > 1:
        finding = RuleFinding(
            rule_id="R13_MULTIPLE_ACCOUNTS_SAME_IMAGE",
            title="Avatar Reused Across Unrelated Accounts",
            category="Image Verification Signals",
            severity=SeverityEnum.HIGH,
            triggered=True,
            score_delta=22.0,
            explanation=f"Avatar image is used by {features.unrelated_image_account_count} unrelated social media handles across different networks.",
            recommendation="Confirm if this is a syndicated brand account or duplicate imposter network."
        )
        triggered_rules.append(finding)
        cat_deltas["Image Verification Signals"] += finding.score_delta

    # ---------------------------------------------------------
    # SCORE CALCULATION & NORMALIZATION
    # ---------------------------------------------------------
    raw_risk_score = sum(r.score_delta for r in triggered_rules)
    raw_positive_discount = abs(sum(p.score_delta for p in positive_signals))

    # Base score math: raw risk minus positive discounts
    total_score = max(0.0, raw_risk_score - raw_positive_discount)
    # Clamp normalized score between 0.0 and 100.0
    normalized_score = min(100.0, round(total_score, 1))

    # Calculate category scores breakdown
    category_scores_dict: Dict[str, CategoryScore] = {}
    for cat in categories:
        delta = max(0.0, cat_deltas[cat])
        max_val = cat_max[cat]
        pct = min(100.0, round((delta / max_val) * 100.0, 1))
        category_scores_dict[cat] = CategoryScore(
            category_name=cat,
            score=round(delta, 1),
            max_possible=max_val,
            percentage=pct
        )

    return normalized_score, triggered_rules, positive_signals, category_scores_dict
