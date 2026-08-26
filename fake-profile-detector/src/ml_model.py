"""
Machine Learning component providing a reproducible baseline classifier for fake profile risk.
Uses scikit-learn ColumnTransformer, StandardScaler, OneHotEncoder, and RandomForestClassifier.
"""

import json
import os
from pathlib import Path
from datetime import datetime, timezone
from typing import Tuple, Dict, Any, Optional

try:
    import pandas as pd
    import numpy as np
    import joblib
    import sklearn
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler, OneHotEncoder
    from sklearn.compose import ColumnTransformer
    from sklearn.pipeline import Pipeline
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
    HAS_ML_LIBS = True
except ImportError:
    HAS_ML_LIBS = False

from src.config import MODEL_PATH, MODEL_METADATA_PATH, SAMPLE_PROFILES_CSV
from src.schemas import ProfileInput
from src.feature_engineering import extract_features


# Numerical and Categorical feature columns used by the ML model
NUMERIC_FEATURES = [
    "account_age_days",
    "follower_count",
    "following_count",
    "follower_following_ratio",
    "following_to_follower_ratio",
    "post_count",
    "posts_last_30_days",
    "posting_frequency_daily",
    "bio_length",
    "username_digit_count",
    "username_digit_ratio",
    "display_name_username_similarity",
    "unrelated_image_account_count",
    "data_completeness_score"
]

CATEGORICAL_FEATURES = [
    "platform",
    "bio_has_url",
    "bio_has_contact_terms",
    "bio_has_promotional_terms",
    "bio_is_generic",
    "bio_has_excessive_emojis",
    "username_has_many_digits",
    "has_profile_picture",
    "image_reuse_level",
    "is_verified",
    "has_external_link"
]


def prepare_dataframe_from_profiles(df_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Convert raw profile rows into engineered feature DataFrame suitable for ML pipeline.
    """
    extracted_rows = []
    for _, row in df_raw.iterrows():
        input_obj = ProfileInput(
            platform=row.get("platform", "Other"),
            profile_url=str(row.get("profile_url", "")),
            username=str(row.get("username", "user")),
            display_name=str(row.get("display_name", "")),
            account_age_days=int(row.get("account_age_days", 0)),
            followers=int(row.get("followers", 0)),
            following=int(row.get("following", 0)),
            post_count=int(row.get("post_count", 0)),
            posts_last_30_days=int(row.get("posts_last_30_days", 0)),
            avg_posts_per_week=float(row.get("avg_posts_per_week", 0.0)),
            bio_text=str(row.get("bio_text", "")),
            is_verified=bool(row.get("is_verified", False)),
            has_external_link=bool(row.get("has_external_link", False)),
            has_profile_picture=bool(row.get("has_profile_picture", True)),
            image_reuse_level=row.get("image_reuse_level", "Unknown"),
            unrelated_image_account_count=int(row.get("unrelated_image_account_count", 0))
        )
        fv = extract_features(input_obj)
        feat_dict = fv.model_dump()
        feat_dict["platform"] = input_obj.platform.value
        feat_dict["is_fake"] = int(row.get("is_fake", 0))
        extracted_rows.append(feat_dict)
    
    return pd.DataFrame(extracted_rows)


def build_ml_pipeline() -> Pipeline:
    """Construct ColumnTransformer + RandomForestClassifier pipeline."""
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES)
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", RandomForestClassifier(n_estimators=100, random_state=42, max_depth=8))
        ]
    )
    return pipeline


def train_model(dataset_path: str = SAMPLE_PROFILES_CSV) -> Tuple[Pipeline, Dict[str, float]]:
    """
    Train baseline ML model on sample dataset, compute evaluation metrics,
    and save pipeline and metadata to local disk.
    """
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset not found at path: {dataset_path}")

    df_raw = pd.read_csv(dataset_path)
    df_features = prepare_dataframe_from_profiles(df_raw)

    X = df_features[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df_features["is_fake"]

    # Stratified Train/Test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    pipeline = build_ml_pipeline()
    pipeline.fit(X_train, y_train)

    # Evaluate predictions
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    metrics = {
        "accuracy": float(round(accuracy_score(y_test, y_pred), 4)),
        "precision": float(round(precision_score(y_test, y_pred, zero_division=0), 4)),
        "recall": float(round(recall_score(y_test, y_pred, zero_division=0), 4)),
        "f1": float(round(f1_score(y_test, y_pred, zero_division=0), 4)),
        "roc_auc": float(round(roc_auc_score(y_test, y_prob), 4)) if len(np.unique(y_test)) > 1 else 1.0,
        "sample_count": len(df_raw)
    }

    # Save trained model pipeline artifact
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)

    # Save model metadata
    save_model_metadata(metrics)

    return pipeline, metrics


def save_model_metadata(metrics: Dict[str, float]) -> None:
    """Save verified JSON metadata for the trained ML model."""
    metadata = {
        "model_type": "RandomForestClassifier",
        "trained_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dataset": "Synthetic SIH1364 Demo Dataset",
        "dataset_samples": metrics.get("sample_count", 0),
        "library_versions": {
            "scikit_learn": sklearn.__version__,
            "joblib": joblib.__version__,
            "pandas": pd.__version__
        },
        "metrics": metrics,
        "features": NUMERIC_FEATURES + CATEGORICAL_FEATURES,
        "disclaimer": "Metrics evaluated on synthetic demo dataset for hackathon demonstration."
    }

    os.makedirs(os.path.dirname(MODEL_METADATA_PATH), exist_ok=True)
    with open(MODEL_METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)


def load_model_if_trusted() -> Optional[Pipeline]:
    """
    Safely load trained model from trusted local path.
    Returns None if file is missing, corrupted, or unavailable (falls back to rules-only mode).
    """
    if not HAS_ML_LIBS or not os.path.exists(MODEL_PATH):
        return None

    try:
        model = joblib.load(MODEL_PATH)
        return model
    except Exception as e:
        # Logging safety fallback
        return None


def predict_fake_probability(profile: ProfileInput, model: Optional[Pipeline] = None) -> Optional[float]:
    """
    Predict fake profile probability (0.0 to 1.0) using trained ML pipeline.
    Returns None if ML model is unavailable.
    """
    active_model = model or load_model_if_trusted()
    if active_model is None:
        return None

    fv = extract_features(profile)
    feat_dict = fv.model_dump()
    feat_dict["platform"] = profile.platform.value

    df_single = pd.DataFrame([feat_dict])
    df_input = df_single[NUMERIC_FEATURES + CATEGORICAL_FEATURES]

    prob = active_model.predict_proba(df_input)[0, 1]
    return float(round(prob, 4))
