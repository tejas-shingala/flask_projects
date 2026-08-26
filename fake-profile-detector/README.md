# AI-Based Fake Social Media Profile Detection & Reporting System (SIH1364)

[![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/framework-Streamlit-red.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An explainable, production-ready decision-support web application developed for **Smart India Hackathon (Problem ID: SIH1364)**. The application evaluates suspicious profile indicators, combines a transparent 70% rules engine with a 30% machine learning classifier, displays interactive risk evidence cards, and provides local incident report logging.

---

## 📌 Problem Mapping (SIH1364)

- **Challenge:** Pervasive fake social media profiles, impersonation accounts, romance scams, and automated spambots.
- **Goal:** Build an accessible system that accepts manual profile metadata, JSON payloads, or screenshots, extracts quantitative risk features, computes an explainable risk score (0–100), classifies profiles into **Genuine**, **Suspicious**, or **Likely Fake**, and supports evidence-backed reporting.
- **Privacy & Safety First:** Operates strictly without unauthorized platform scraping, platform login automation, or black-box algorithms.

---

## 📐 System Architecture

```
+-----------------------------------------------------------------------------------+
|                                 Streamlit UI (app.py)                             |
|  [ Dashboard ]  [ Profile Analysis ]  [ Report Profile ]  [ Reports Database ]    |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                               Business Logic Layer                                |
|  - profile_parser.py   : Validates JSON / Form / Screenshot OCR                   |
|  - feature_engineering.py : Extracts 20+ safe quantitative features                |
|  - rules_engine.py     : 16 transparent scoring rules & positive signals          |
|  - ml_model.py         : RandomForest classifier (ColumnTransformer + Scaler)    |
|  - image_analysis.py   : Reverse-image match provider interface (Demo adapter)     |
|  - analysis_service.py : Orchestrates 70% Rules + 30% ML hybrid ensemble          |
|  - report_service.py   : Generates unique report IDs & CSV/JSON export engines     |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                                Data & Persistence                                 |
|  - SQLite Database     : Local database storing profiles & reports tables         |
|  - sample_profiles.csv : 45+ synthetic demo profiles for model training           |
+-----------------------------------------------------------------------------------+
```

---

## 📁 Folder Structure

```
fake-profile-detector/
├── app.py                      # Main Streamlit Web Application
├── requirements.txt            # Python Dependencies
├── .env.example                # Environment Variable Template
├── README.md                   # System Documentation & Guide
├── DEMO_GUIDE.md               # Quick Judge Demo Script
├── LICENSE                     # MIT License
├── .gitignore                  # Git Ignore Rules
├── Dockerfile                  # Container Build Script
├── docker-compose.yml          # Docker Compose Config
├── pytest.ini                  # Pytest Test Config
├── data/
│   ├── sample_profiles.csv     # 45+ Synthetic Profile Dataset
│   └── README.md
├── models/
│   ├── fake_profile_model.joblib # Saved Baseline ML Model
│   ├── model_metadata.json    # Trained Model Evaluation Metrics
│   └── README.md
├── reports/
│   └── .gitkeep                # Export Files Folder
├── src/
│   ├── __init__.py
│   ├── config.py              # Settings, Thresholds & Risk Boundaries
│   ├── schemas.py             # Pydantic v2 Models (Inputs, Features, Results)
│   ├── database.py            # SQLite ORM & Parameterized Queries
│   ├── feature_engineering.py # Numeric & Linguistic Feature Extractor
│   ├── rules_engine.py        # Explainable Rules Engine & Positive Signals
│   ├── ml_model.py            # ML Random Forest Pipeline & Trainer
│   ├── image_analysis.py      # Provider Interface for Reverse Image Search
│   ├── profile_parser.py       # JSON/Manual/OCR Text Parsing Engine
│   ├── report_service.py      # Incident Reporting Workflow & Exports
│   ├── analysis_service.py    # Ensemble Risk Scoring Engine
│   └── utils.py               # Sanitization, Levenshtein & Formatting Helpers
├── tests/
│   ├── test_features.py       # Feature Extraction Tests
│   ├── test_rules.py          # Rules Engine Tests
│   ├── test_analysis.py       # Analysis Service Tests
│   └── test_database.py       # SQLite CRUD & Export Tests
└── .cursor/
    └── rules/
        └── project.mdc
```

---

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.11 or higher
- Git

### 1. Virtual Environment Setup

#### Windows (PowerShell / Command Prompt):
```powershell
python -m venv venv
.\venv\Scripts\activate
```

#### macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Installation
```bash
pip install -r requirements.txt
```

### 3. Run Application
```bash
streamlit run app.py
```
The application will open automatically in your browser at `http://localhost:8501`.

---

## 🧪 Running Automated Tests

Run the complete pytest suite to verify feature extraction, zero-division safety, rule engine heuristics, and SQLite database persistence:

```bash
pytest
```

---

## 🐳 Docker Deployment

To build and run using Docker:

```bash
docker-compose up --build
```
Access the application at `http://localhost:8501`.

---

## ⚖️ Risk Engine & Scoring Methodology

Risk scores are normalized on a scale from **0 to 100**:

| Risk Score | Classification | Action Guidance |
| :--- | :--- | :--- |
| **0 – 34** | 🟢 **Genuine** | Low risk profile. Standard interaction permissible. |
| **35 – 64** | 🟡 **Suspicious** | Moderate risk. Exercise caution; do not click unverified links. |
| **65 – 100** | 🔴 **Likely Fake** | High risk. Avoid sharing personal data. File incident report. |

### Hybrid Score Formula
- **Rules Engine Score (70%):** Sum of positive and negative heuristic score deltas across Account Metadata, Network Signals, Activity Signals, Bio/Text Signals, and Image Verification.
- **Machine Learning Probability (30%):** RandomForestClassifier probability prediction trained on synthetic profiles dataset.
- **Rules-Only Fallback:** If no trained model artifact is found, the system automatically falls back to 100% rules-only mode.

---

## 🛡️ Privacy, Ethics & Security

1. **No Social Media Scraping:** Operates purely on user-provided profile metadata or screenshot OCR, avoiding Terms of Service violations or platform bans.
2. **Exclusion of Protected Attributes:** Strictly excludes race, religion, caste, gender, disability, or nationality from all algorithms.
3. **Data Sanitization:** Sanitizes all input text strings to prevent Cross-Site Scripting (XSS) vulnerabilities.
4. **Parameterized Queries:** All SQLite database interactions use parameterized SQL statements to prevent SQL injection.
5. **Local Storage:** Reports are stored strictly in local SQLite databases (`data/fake_profiles.db`). No automated reports are transmitted to external platforms.

---

## ⚙️ Configuration & Environment Variables

Copy `.env.example` to `.env` to configure optional settings:

```env
APP_ENV=development
RULES_WEIGHT=0.70
ML_WEIGHT=0.30
DATABASE_PATH=data/fake_profiles.db
IMAGE_VERIFICATION_PROVIDER=demo
OPTIONAL_IMAGE_API_KEY=
```

---

## 🔬 Limitations & Future Enhancements

### Dataset & Model Limitations
- The baseline ML classifier is trained on a synthetic dataset (`data/sample_profiles.csv`) created for hackathon demonstration. Metrics on synthetic data should not be presented as real-world production performance.

### Future Enhancements
- Integration with official platform Graph APIs (Meta, X Developer API) where authorized.
- Active integration with commercial reverse-image search providers (TinEye API / Google Cloud Vision API).
- Deep NLP language models (Transformers / BERT) for fine-grained sentiment and fraud intent analysis.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
