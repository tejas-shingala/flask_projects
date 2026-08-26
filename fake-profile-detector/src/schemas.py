"""
Data schemas and models using Pydantic v2 for validation and serialization.
"""

from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class PlatformEnum(str, Enum):
    INSTAGRAM = "Instagram"
    FACEBOOK = "Facebook"
    X_TWITTER = "X (Twitter)"
    LINKEDIN = "LinkedIn"
    OTHER = "Other"


class ImageReuseEnum(str, Enum):
    UNKNOWN = "Unknown"
    NO_MATCH = "No match"
    POSSIBLE_MATCH = "Possible match"
    STRONG_MATCH = "Strong match"


class RiskLevelEnum(str, Enum):
    GENUINE = "Genuine"
    SUSPICIOUS = "Suspicious"
    LIKELY_FAKE = "Likely Fake"


class SeverityEnum(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    POSITIVE = "Positive"  # Reduces risk score


class ReportReasonEnum(str, Enum):
    IMPERSONATION = "Impersonation / Fake Profile"
    SCAM = "Financial Scam / Fraud"
    HARASSMENT = "Harassment / Cyberbullying"
    ROMANCE_SCAM = "Romance Scam"
    FAKE_RECRUITER = "Fake Recruiter / Job Scam"
    SPAM_BOT = "Spam Bot / Automated Spam"
    OTHER = "Other Suspicious Behavior"


class ProfileInput(BaseModel):
    """Raw profile input provided by user or parsed from payload/screenshot."""
    platform: PlatformEnum = PlatformEnum.INSTAGRAM
    profile_url: Optional[str] = ""
    username: str = Field(..., min_length=1, description="Username or handle")
    display_name: str = Field("", description="Full display name shown on profile")
    account_age_days: int = Field(0, ge=0, description="Age of account in days")
    followers: int = Field(0, ge=0, description="Total follower count")
    following: int = Field(0, ge=0, description="Total following count")
    post_count: int = Field(0, ge=0, description="Total posts published")
    posts_last_30_days: int = Field(0, ge=0, description="Posts published in last 30 days")
    avg_posts_per_week: float = Field(0.0, ge=0.0, description="Average posts per week")
    bio_text: str = Field("", description="Biography or profile description text")
    is_verified: bool = Field(False, description="Whether profile has platform verified badge")
    has_external_link: bool = Field(False, description="Whether bio/profile contains external URL")
    has_profile_picture: bool = Field(True, description="Whether avatar image is set")
    image_reuse_level: ImageReuseEnum = ImageReuseEnum.UNKNOWN
    unrelated_image_account_count: int = Field(0, ge=0, description="Number of unrelated profiles using same image")

    @field_validator("profile_url")
    def validate_url(cls, v: Optional[str]) -> str:
        if not v:
            return ""
        v_clean = v.strip()
        if v_clean and not (v_clean.startswith("http://") or v_clean.startswith("https://")):
            return f"https://{v_clean}"
        return v_clean


class FeatureVector(BaseModel):
    """Engineered numeric and boolean features extracted for analysis."""
    account_age_days: int
    follower_count: int
    following_count: int
    follower_following_ratio: float
    following_to_follower_ratio: float
    post_count: int
    posts_last_30_days: int
    posting_frequency_daily: float
    bio_length: int
    bio_has_url: bool
    bio_has_contact_terms: bool
    bio_has_promotional_terms: bool
    bio_is_generic: bool
    bio_has_excessive_emojis: bool
    username_digit_count: int
    username_digit_ratio: float
    username_has_many_digits: bool
    display_name_username_similarity: float
    has_profile_picture: bool
    image_reuse_level: str
    unrelated_image_account_count: int
    is_verified: bool
    has_external_link: bool
    data_completeness_score: float


class RuleFinding(BaseModel):
    """Detailed result of an individual detection rule evaluation."""
    rule_id: str
    title: str
    category: str  # Account Metadata, Network Signals, Activity Signals, Bio/Text Signals, Image Signals
    severity: SeverityEnum
    triggered: bool
    score_delta: float  # Positive adds risk score; negative reduces risk score
    explanation: str
    recommendation: str


class CategoryScore(BaseModel):
    """Aggregated score contribution per indicator category."""
    category_name: str
    score: float
    max_possible: float
    percentage: float


class AnalysisResult(BaseModel):
    """Final comprehensive analysis result containing risk score and evidence breakdown."""
    risk_score: float = Field(..., ge=0.0, le=100.0, description="Overall risk score between 0 and 100")
    classification: RiskLevelEnum
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence in assessment (0.0 to 1.0)")
    summary: str
    scoring_method: str  # 'rules_and_ml' or 'rules_only'
    rules_score: float
    ml_probability: Optional[float] = None
    category_scores: Dict[str, CategoryScore]
    triggered_rules: List[RuleFinding]
    positive_signals: List[RuleFinding]
    limitations: List[str]
    recommendations: List[str]
    input_profile: ProfileInput
    engineered_features: FeatureVector
    analyzed_at_utc: str


class ReportInput(BaseModel):
    """Input payload for submitting a local fake profile incident report."""
    platform: PlatformEnum
    profile_url: str
    username: str
    reason: ReportReasonEnum
    description: str = Field(..., min_length=10, description="Detailed explanation of suspicious activity")
    reporter_name: Optional[str] = ""
    reporter_email: Optional[str] = ""
    evidence_snapshot: Optional[Dict[str, Any]] = None
    user_consent: bool = Field(..., description="User consent agreement check")

    @field_validator("user_consent")
    def validate_consent(cls, v: bool) -> bool:
        if not v:
            raise ValueError("You must confirm consent before submitting a report.")
        return v


class ReportRecord(BaseModel):
    """Report record stored in local SQLite storage."""
    id: int
    report_id: str
    platform: str
    profile_url: str
    username: str
    reason: str
    description: str
    reporter_name: str
    reporter_email: str
    evidence_json: str
    status: str  # Submitted, Under Review, Resolved
    created_at_utc: str
