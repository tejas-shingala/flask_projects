"""
Analysis Service orchestrating hybrid detection scoring, feature extraction,
rule evaluation, ML inference, and persistent database logging.
"""

from typing import List
from src.config import RULES_WEIGHT, ML_WEIGHT, LOW_RISK_MAX, MEDIUM_RISK_MAX
from src.schemas import (
    ProfileInput,
    AnalysisResult,
    RiskLevelEnum,
    RuleFinding,
    SeverityEnum
)
from src.feature_engineering import extract_features
from src.rules_engine import evaluate_rules
from src.ml_model import predict_fake_probability, load_model_if_trusted
from src.database import save_analysis
from src.utils import get_utc_now_iso


def analyze_profile(profile: ProfileInput, save_to_db: bool = True) -> AnalysisResult:
    """
    Perform end-to-end multi-layered risk analysis on a profile input.

    Combines:
    - 70% Transparent Weighted Rules Score
    - 30% ML Random Forest Fake Probability (if trained model available)

    Returns fully typed, JSON-serializable AnalysisResult.
    """
    # 1. Feature Engineering
    features = extract_features(profile)

    # 2. Rule-Based Evaluation
    rules_score, triggered_rules, positive_signals, category_scores = evaluate_rules(profile, features)

    # 3. Machine Learning Inference (If trusted model artifact available)
    ml_model = load_model_if_trusted()
    ml_prob = predict_fake_probability(profile, model=ml_model)

    if ml_prob is not None:
        scoring_method = "rules_and_ml"
        # Ensemble combination: 70% rules + 30% ML probability (scaled 0-100)
        ml_score_scaled = ml_prob * 100.0
        final_risk_score = round((rules_score * RULES_WEIGHT) + (ml_score_scaled * ML_WEIGHT), 1)
    else:
        scoring_method = "rules_only"
        final_risk_score = round(rules_score, 1)

    # Clamp risk score boundaries between 0.0 and 100.0
    final_risk_score = max(0.0, min(100.0, final_risk_score))

    # 4. Determine Risk Classification Label
    if final_risk_score <= LOW_RISK_MAX:
        classification = RiskLevelEnum.GENUINE
    elif final_risk_score <= MEDIUM_RISK_MAX:
        classification = RiskLevelEnum.SUSPICIOUS
    else:
        classification = RiskLevelEnum.LIKELY_FAKE

    # 5. Calculate Confidence Rating
    # Higher data completeness yields higher confidence
    confidence = min(0.98, max(0.50, round(0.50 + (features.data_completeness_score * 0.45), 2)))

    # 6. Synthesize Plain-Language Summary
    summary = generate_summary(profile, final_risk_score, classification, triggered_rules, positive_signals, scoring_method)

    # 7. Compile Limitations & Next Steps
    limitations = [
        "Analysis relies on submitted profile parameters without live network scraping.",
        "Image reverse search operates in safe offline demo mode unless external API keys are configured.",
        "Social media fraud patterns evolve rapidly; risk assessment serves as decision support, not absolute proof."
    ]

    recommendations = compile_recommendations(classification, triggered_rules)

    result = AnalysisResult(
        risk_score=final_risk_score,
        classification=classification,
        confidence_score=confidence,
        summary=summary,
        scoring_method=scoring_method,
        rules_score=rules_score,
        ml_probability=ml_prob,
        category_scores=category_scores,
        triggered_rules=triggered_rules,
        positive_signals=positive_signals,
        limitations=limitations,
        recommendations=recommendations,
        input_profile=profile,
        engineered_features=features,
        analyzed_at_utc=get_utc_now_iso()
    )

    # 8. Save snapshot to SQLite database
    if save_to_db:
        try:
            save_analysis(result)
        except Exception:
            # Continue even if database save fails non-critically
            pass

    return result


def generate_summary(
    profile: ProfileInput,
    score: float,
    classification: RiskLevelEnum,
    triggered: List[RuleFinding],
    positives: List[RuleFinding],
    method: str
) -> str:
    """Generate human-readable summary paragraph of analysis findings."""
    username = profile.username
    platform = profile.platform.value

    high_severity_count = sum(1 for r in triggered if r.severity == SeverityEnum.HIGH)

    if classification == RiskLevelEnum.GENUINE:
        msg = f"Profile @{username} on {platform} presents a low risk score of {score}/100 and is classified as **Genuine**."
        if positives:
            msg += f" Key positive signals include {positives[0].title.lower()}."
        return msg

    elif classification == RiskLevelEnum.SUSPICIOUS:
        msg = f"Profile @{username} on {platform} received a moderate risk score of {score}/100 and is classified as **Suspicious**."
        if triggered:
            msg += f" Flags were raised due to {triggered[0].title.lower()}."
        return msg

    else:
        msg = f"Profile @{username} on {platform} received a high risk score of {score}/100 and is classified as **Likely Fake**."
        if high_severity_count > 0:
            msg += f" {high_severity_count} high-severity anomaly indicator(s) were detected."
        return msg


def compile_recommendations(classification: RiskLevelEnum, triggered: List[RuleFinding]) -> List[str]:
    """Compile actionable next steps for the security analyst or end user."""
    recs = []
    if classification == RiskLevelEnum.GENUINE:
        recs.append("Standard interaction permissible. Report only if unexpected suspicious links are sent.")
        recs.append("Verify identity via secondary official website if conducting financial transactions.")
    elif classification == RiskLevelEnum.SUSPICIOUS:
        recs.append("Exercise elevated caution. Do not click unverified external links sent in direct messages.")
        recs.append("Cross-reference the username on Google or company directory websites.")
        recs.append("Consider filing a local incident report if unprompted financial solicitations occur.")
    else:
        recs.append("High probability of imposter or spam account. Avoid sharing personal or financial details.")
        recs.append("Block account and submit a local incident report via the 'Report Profile' tab.")
        recs.append("If this account is impersonating you or your brand, file an official report directly on the native platform.")

    return recs
