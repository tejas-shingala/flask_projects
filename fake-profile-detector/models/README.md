# Models Directory

This directory stores trained ML model artifacts and metadata.

- `fake_profile_model.joblib`: Serialized scikit-learn pipeline (RandomForestClassifier + ColumnTransformer).
- `model_metadata.json`: Verified training parameters, feature lists, evaluation metrics, and dataset provenance details.

> **Security Requirement:** Model files are loaded strictly from local trusted paths. If no valid model is found, the system defaults to transparent rules-only mode.
