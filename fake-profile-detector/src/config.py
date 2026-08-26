"""
Configuration management for AI-Based Fake Profile Detection System (SIH1364).
"""

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"

# Ensure essential directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Database settings
DATABASE_PATH = str(BASE_DIR / os.getenv("DATABASE_PATH", "data/fake_profiles.db"))

# Machine Learning & Rules Ensemble Weights
RULES_WEIGHT = float(os.getenv("RULES_WEIGHT", 0.70))
ML_WEIGHT = float(os.getenv("ML_WEIGHT", 0.30))

# Risk Classification Boundaries (Score scale: 0 to 100)
LOW_RISK_MAX = 34      # 0 - 34: Genuine
MEDIUM_RISK_MAX = 64   # 35 - 64: Suspicious
# 65 - 100: Likely Fake

CLASSIFICATION_LABELS = {
    "GENUINE": "Genuine",
    "SUSPICIOUS": "Suspicious",
    "LIKELY_FAKE": "Likely Fake"
}

# Image Verification Settings
IMAGE_VERIFICATION_PROVIDER = os.getenv("IMAGE_VERIFICATION_PROVIDER", "demo")
OPTIONAL_IMAGE_API_KEY = os.getenv("OPTIONAL_IMAGE_API_KEY", "")

# Model File Paths
MODEL_PATH = str(BASE_DIR / os.getenv("MODEL_PATH", "models/fake_profile_model.joblib"))
MODEL_METADATA_PATH = str(BASE_DIR / os.getenv("MODEL_METADATA_PATH", "models/model_metadata.json"))
SAMPLE_PROFILES_CSV = str(DATA_DIR / "sample_profiles.csv")

# Thresholds for Rule Engine
RULE_THRESHOLDS = {
    # Account Age (days)
    "VERY_NEW_ACCOUNT_DAYS": 7,      # < 7 days -> High Risk
    "NEW_ACCOUNT_DAYS": 30,          # < 30 days -> Medium Risk
    "ESTABLISHED_ACCOUNT_DAYS": 180, # > 180 days -> Positive signal

    # Follower / Following Ratios
    "HIGH_FOLLOWING_TO_FOLLOWER_RATIO": 5.0,  # Following 5x more than followers -> Medium Risk
    "EXTREME_FOLLOWING_TO_FOLLOWER_RATIO": 20.0, # Following 20x more -> High Risk
    "VERY_LOW_FOLLOWERS": 10,                 # < 10 followers -> Low/Medium Risk

    # Post Activity & Spambot Behavior
    "HIGH_DAILY_POSTING_RATE": 15.0, # > 15 posts/day for young account -> High Risk
    "ZERO_POSTS_WITH_HIGH_FOLLOWING": 100, # 0 posts but following > 100 -> Medium Risk

    # Text & Bio Flags
    "MAX_DIGIT_RATIO_USERNAME": 0.40, # Username > 40% digits -> Medium Risk
    "MIN_BIO_LENGTH": 10,
    "EXCESSIVE_EMOJI_COUNT": 6,

    # Image Reuse
    "IMAGE_REUSE_STRONG_SCORE": 35.0,
    "IMAGE_REUSE_POSSIBLE_SCORE": 18.0,
    "IMAGE_REUSE_MULTIPLE_ACCOUNTS_SCORE": 25.0,
}
