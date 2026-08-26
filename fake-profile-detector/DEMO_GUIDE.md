# 🚀 SIH1364 Demo & Judging Guide

## Project Title
**AI-Based Fake Social Media Profile Detection & Reporting System**  
**Problem ID:** SIH1364

---

## 🎯 Quick 3-Minute Presentation Script for Judges

### 1. Introduction (30 Seconds)
> "Honorable judges, fake social media profiles drive impersonation, romance scams, job fraud, and bot spam. Our solution, **Antigravity Shield**, is a transparent, explainable decision-support web application that evaluates suspicious indicators, combines a 70% rules engine with a 30% machine learning classifier, and logs evidence-backed incident reports locally."

### 2. Live Demonstration Steps (2 Minutes)

#### Step 1: Dashboard Overview
- Launch application: `streamlit run app.py`
- Highlight the **Status Badges** in sidebar: `Demo Mode`, `No Platform Scraping`, `Local Storage`.
- Point out the **Privacy & Ethical Use Disclaimer** prohibiting discrimination on protected personal attributes.

#### Step 2: Test Demo Presets & Transparent Scoring
- Click **🔍 Profile Analysis** in the sidebar navigation.
- Click **🟩 Load Demo Genuine Profile** -> Click **🔍 Analyze Profile Risk**.
  - Show Score (**< 34: Genuine**).
  - Show Positive Authenticity Signals (Verified status, long-term established history).
- Click **🟥 Load Demo Suspicious Profile** -> Click **🔍 Analyze Profile Risk**.
  - Show Score (**> 65: Likely Fake**).
  - Show Evidence Cards (Extremely new account, 300x following ratio, reverse image reuse match, crypto scam bio keywords).
  - Highlight plain-language summary and category breakdown.

#### Step 3: Local Incident Reporting
- Click **🚩 File Incident Report** on the results page.
- Note how the target profile username and evidence are pre-populated.
- Check the consent box and click **Submit Local Incident Report**.
- Show the unique generated Reference ID (e.g. `RPT-2026-X8K92`).

#### Step 4: Reports Database & Export
- Click **📊 Reports Database** in the sidebar.
- Show the stored report table.
- Click **📥 Export Reports to CSV** or **JSON** to show data portability.

---

## 🏆 Key Strengths to Highlight to Judges

1. **Explainable AI:** Unlike black-box models, every score point is justified with human-readable explanations and actionable recommendations.
2. **Safe & Non-Invasive:** Operates without scraping platforms, violating Terms of Service, or requiring credentials.
3. **Reproducible Baseline:** Includes synthetic dataset with 45+ samples and trainable Random Forest pipeline.
4. **Production-Ready Architecture:** Clean separation of concerns (Schemas, Feature Engineering, Rules Engine, ML Model, SQLite Database, Streamlit UI).
