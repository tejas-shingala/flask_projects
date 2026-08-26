

import json
import streamlit as st
import pandas as pd
from PIL import Image

try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

from src.config import LOW_RISK_MAX, MEDIUM_RISK_MAX, RULES_WEIGHT, ML_WEIGHT
from src.schemas import (
    ProfileInput, PlatformEnum, ImageReuseEnum, RiskLevelEnum,
    ReportInput, ReportReasonEnum
)
from src.analysis_service import analyze_profile
from src.report_service import submit_report, get_all_reports, export_reports_csv, export_reports_json
from src.profile_parser import parse_json_profile, extract_text_from_image, parse_ocr_text_to_profile, auto_enrich_profile_intelligence
from src.ml_model import train_model, load_model_if_trusted
from src.database import get_reports_count, get_analyses_count, update_report_status
from src.auth import require_authentication, render_user_sidebar_status



# Page Setup
st.set_page_config(
    page_title="Fake Profile Detector | SIH1364",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Rich Amethyst & Gold Theme Styling (No Light Colors, No Dark Navy/Black, No Blue, No White)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Retheme Streamlit's Top Header Bar */
    header[data-testid="stHeader"], .stApp > header {
        background-color: #3B0764 !important;
    }

    /* Main App Background - Rich Amethyst Purple */
    .stApp {
        background-color: #4C1D95 !important;
        color: #F3E8FF !important;
    }
    .stSidebar {
        background-color: #3B0764 !important;
        border-right: 2px solid #6D28D9 !important;
    }

    /* Force all text elements to soft lilac / warm gold */
    p, span, h1, h2, h3, h4, h5, h6, label, div {
        color: #F3E8FF;
    }

    /* Large Prominent Metric & Overview Modules */
    div[data-testid="stMetric"] {
        background: #5B21B6 !important;
        border: 2px solid #7C3AED !important;
        border-left: 8px solid #F59E0B !important;
        border-radius: 16px !important;
        padding: 24px 28px !important;
        box-shadow: 0 6px 20px rgba(46, 16, 101, 0.35) !important;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        border-color: #F59E0B !important;
        box-shadow: 0 8px 25px rgba(245, 158, 11, 0.3) !important;
    }
    div[data-testid="stMetricLabel"] p, div[data-testid="stMetricLabel"] span {
        color: #DDD6FE !important;
        font-weight: 800 !important;
        font-size: 0.95rem !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    div[data-testid="stMetricValue"] div, div[data-testid="stMetricValue"] span {
        color: #FBBF24 !important;
        font-weight: 900 !important;
        font-size: 2.6rem !important;
    }

    .badge-container {
        display: flex;
        gap: 10px;
        margin-bottom: 18px;
        flex-wrap: wrap;
    }
    .custom-badge {
        padding: 6px 16px;
        border-radius: 14px;
        font-size: 0.9rem;
        font-weight: 800;
        color: #2E1065 !important;
    }
    .badge-demo { background-color: #DDD6FE !important; }
    .badge-no-scraping { background-color: #FBBF24 !important; }
    .badge-local { background-color: #34D399 !important; }

    /* Risk Score Hero Cards */
    .card-genuine {
        background: #065F46 !important;
        border: 2px solid #10B981 !important;
        border-radius: 16px !important;
        padding: 26px !important;
        margin-bottom: 18px !important;
        box-shadow: 0 6px 20px rgba(16, 185, 129, 0.25) !important;
        color: #A7F3D0 !important;
    }
    .card-suspicious {
        background: #78350F !important;
        border: 2px solid #F59E0B !important;
        border-radius: 16px !important;
        padding: 26px !important;
        margin-bottom: 18px !important;
        box-shadow: 0 6px 20px rgba(245, 158, 11, 0.25) !important;
        color: #FDE68A !important;
    }
    .card-fake {
        background: #881337 !important;
        border: 2px solid #F43F5E !important;
        border-radius: 16px !important;
        padding: 26px !important;
        margin-bottom: 18px !important;
        box-shadow: 0 6px 20px rgba(244, 63, 94, 0.25) !important;
        color: #FECDD3 !important;
    }

    /* LARGE PROMINENT SIDEBAR NAVIGATION MODULE TILES */
    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {
        gap: 16px !important;
        margin-top: 15px !important;
        display: flex !important;
        flex-direction: column !important;
        width: 100% !important;
    }

    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label,
    div[data-testid="stSidebar"] label[data-baseweb="radio"] {
        background: #5B21B6 !important;
        border: 2px solid #7C3AED !important;
        border-radius: 16px !important;
        padding: 18px 22px !important;
        width: 100% !important;
        display: flex !important;
        align-items: center !important;
        box-shadow: 0 6px 18px rgba(46, 16, 101, 0.35) !important;
        cursor: pointer !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        margin-bottom: 6px !important;
    }

    div[data-testid="stSidebar"] label[data-baseweb="radio"] div[data-baseweb="radio"] {
        transform: scale(1.3) !important;
        margin-right: 14px !important;
    }

    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label:hover,
    div[data-testid="stSidebar"] label[data-baseweb="radio"]:hover {
        background: #6D28D9 !important;
        border-color: #F59E0B !important;
        transform: translateX(6px) !important;
        box-shadow: 0 8px 22px rgba(245, 158, 11, 0.3) !important;
    }

    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label p,
    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label span,
    div[data-testid="stSidebar"] label[data-baseweb="radio"] p,
    div[data-testid="stSidebar"] label[data-baseweb="radio"] span {
        font-size: 1.25rem !important;
        font-weight: 800 !important;
        color: #F3E8FF !important;
        letter-spacing: 0.3px !important;
        margin: 0 !important;
    }

    /* Active Selected Navigation Tile */
    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label[aria-checked="true"],
    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label[data-checked="true"],
    div[data-testid="stSidebar"] label[data-baseweb="radio"][aria-checked="true"] {
        background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%) !important;
        border: 2px solid #FBBF24 !important;
        border-left: 8px solid #B45309 !important;
        box-shadow: 0 8px 25px rgba(245, 158, 11, 0.45) !important;
        transform: scale(1.02) !important;
    }

    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label[aria-checked="true"] p,
    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label[aria-checked="true"] span,
    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label[data-checked="true"] p,
    div[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label[data-checked="true"] span,
    div[data-testid="stSidebar"] label[data-baseweb="radio"][aria-checked="true"] p,
    div[data-testid="stSidebar"] label[data-baseweb="radio"][aria-checked="true"] span {
        color: #2E1065 !important;
        font-weight: 900 !important;
        font-size: 1.3rem !important;
    }

    /* Severity Colors */
    .sev-high { color: #F43F5E !important; font-weight: bold; }
    .sev-med { color: #F59E0B !important; font-weight: bold; }
    .sev-low { color: #A7F3D0 !important; font-weight: bold; }
    .sev-positive { color: #34D399 !important; font-weight: bold; }

    /* Buttons */
    .stButton>button {
        border-radius: 12px !important;
        font-weight: 800 !important;
        padding: 14px 24px !important;
        font-size: 1.1rem !important;
    }
    .stButton>button[kind="primary"] {
        background: #F59E0B !important;
        border: none !important;
        box-shadow: 0 4px 14px rgba(245, 158, 11, 0.3) !important;
        color: #2E1065 !important;
    }
    .stButton>button[kind="primary"]:hover {
        background: #D97706 !important;
        color: #2E1065 !important;
        box-shadow: 0 6px 18px rgba(245, 158, 11, 0.4) !important;
    }
</style>
""", unsafe_allow_html=True)


# Require User Authentication before loading main app UI
require_authentication()


# Initialize Session State Variables
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "report_prefill_profile" not in st.session_state:
    st.session_state.report_prefill_profile = None

if "form_preset_data" not in st.session_state:
    st.session_state.form_preset_data = None


# Helper Presets for Instant Demonstration
PRESET_GENUINE = ProfileInput(
    platform=PlatformEnum.LINKEDIN,
    profile_url="https://linkedin.com/in/ananya-sharma-tech",
    username="ananya_sharma_tech",
    display_name="Ananya Sharma",
    account_age_days=850,
    followers=3400,
    following=620,
    post_count=180,
    posts_last_30_days=6,
    avg_posts_per_week=1.5,
    bio_text="Senior Cloud Architect at TechCorp India. Writing about AWS, DevOps & Distributed Systems.",
    is_verified=True,
    has_external_link=True,
    has_profile_picture=True,
    image_reuse_level=ImageReuseEnum.NO_MATCH,
    unrelated_image_account_count=0
)

PRESET_SUSPICIOUS = ProfileInput(
    platform=PlatformEnum.INSTAGRAM,
    profile_url="https://instagram.com/crypto_guaranteed_profit_998",
    username="crypto_guaranteed_profit_998",
    display_name="Crypto Investment Official",
    account_age_days=4,
    followers=12,
    following=3800,
    post_count=95,
    posts_last_30_days=95,
    avg_posts_per_week=22.0,
    bio_text="DM for 100x guaranteed daily crypto profit! WhatsApp +91-9876543210. Limited slots! 🚀🔥💰",
    is_verified=False,
    has_external_link=True,
    has_profile_picture=True,
    image_reuse_level=ImageReuseEnum.STRONG_MATCH,
    unrelated_image_account_count=5
)


# Sidebar Header & Branding
st.sidebar.markdown("""
<div style="background: #5B21B6; padding: 18px 16px; border-radius: 16px; border: 2px solid #7C3AED; margin-bottom: 18px; box-shadow: 0 4px 12px rgba(46, 16, 101, 0.3);">
    <div style="display: flex; align-items: center; gap: 14px;">
        <img src="https://img.icons8.com/color/96/000000/shield.png" width="48"/>
        <div>
            <h1 style="margin: 0; color: #F3E8FF; font-size: 1.7rem; font-weight: 900; letter-spacing: -0.5px; font-family: 'Inter', sans-serif;">TEZ SHIELD</h1>
            <div style="color: #FBBF24; font-size: 0.78rem; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; margin-top: 2px;">⚡ AI DEFENSE ENGINE</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Render Active User Session Badge and Logout Button
render_user_sidebar_status()

st.sidebar.markdown("<p style='font-size:1.02rem; font-weight:800; color:#FBBF24; margin-top:15px; margin-bottom:10px; text-transform:uppercase; letter-spacing:1.5px; font-family: sans-serif;'>❖ NAVIGATION</p>", unsafe_allow_html=True)


nav_selection = st.sidebar.radio(
    "Select Screen",
    ["🏠 Home / Dashboard", "🔍 Profile Analysis", "🚩 Report Profile", "📊 Reports Database", "🤖 Model & Rules Status"],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.info("""
**Quick Guide:**
- Use **Profile Analysis** to test presets or manual inputs.
- Inspect transparent rule breakdowns & positive signals.
- File local incident reports with auto-generated IDs.
""")


# ==============================================================================
# SCREEN A: HOME / DASHBOARD
# ==============================================================================
if nav_selection == "🏠 Home / Dashboard":
    st.markdown("""
    <div style="background: #5B21B6; padding: 26px 32px; border-radius: 18px; border: 2px solid #7C3AED; box-shadow: 0 10px 30px rgba(46, 16, 101, 0.3); margin-bottom: 25px;">
        <h1 style="color: #F3E8FF; margin: 0; font-size: 2.1rem; font-weight: 900; display: flex; align-items: center; gap: 12px; flex-wrap: wrap;">
            <span>🛡️ TEZ SHIELD</span>
            <span style="font-size: 0.8rem; background: #7C3AED; color: #FBBF24; padding: 4px 14px; border-radius: 20px; border: 1px solid #9333EA; font-weight: 800;">AI PROFILE DEFENSE</span>
        </h1>
        <p style="color: #DDD6FE; margin: 10px 0 0 0; font-size: 1rem; line-height: 1.6; font-weight: 600;">Advanced AI-based decision-support engine for fake social media profile detection, explainable risk scoring, and local evidence incident reporting.</p>
    </div>
    """, unsafe_allow_html=True)






    # Overview Cards
    col1, col2, col3 = st.columns(3)
    reports_count = get_reports_count()
    analyses_count = get_analyses_count()

    with col1:
        st.metric(label="Local Reports Filed", value=f"{reports_count}")
    with col2:
        st.metric(label="Analyses Performed", value=f"{analyses_count}")
    with col3:
        st.metric(label="Active Heuristic Rules", value="16 Rules + AI")

    st.markdown("---")

    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        st.markdown("### 📋 Risk Category Legend")
        st.markdown("""
        - 🟢 **0 – 34 (Genuine):** Complete profile with established history, organic follower ratios, or verified credentials.
        - 🟡 **35 – 64 (Suspicious):** Elevating risk indicators such as high following ratios, recent creation, or generic bio text.
        - 🔴 **65 – 100 (Likely Fake):** Multiple high-severity red flags present (e.g., photo reuse, financial scam keywords, aggressive bot posting).
        """)

        st.markdown("### 🔒 Privacy & Ethical Use Disclaimer")
        st.warning("""
        **Ethical & Privacy Notice:**
        - This system operates entirely on user-provided profile parameters or pasted data.
        - **No Automated Scraping:** It does not interact with live social platforms or bypass logins.
        - **Decision Support:** Risk scores provide decision support and explainable evidence. They do not constitute legal proof of identity.
        - **Protected Attributes:** Race, religion, caste, gender, disability, and nationality are strictly excluded from all analysis algorithms.
        """)

        if st.button("🚀 Start Profile Analysis Now", type="primary", use_container_width=True):
            st.session_state.form_preset_data = PRESET_SUSPICIOUS
            st.rerun()

    with col_right:
        st.markdown("### 🛡️ Defense Engine Capabilities")
        
        with st.container():
            st.markdown("#### 👤 Impersonation & Clone Detection")
            st.caption("Detects username similarity anomalies, Levenshtein distance offsets, and verified status spoofing.")
            
            st.markdown("#### 🤖 Bot & Spambot Behavior Analysis")
            st.caption("Flags mass automated follow-harvesting (>20x ratios), zero-post following spikes, and daily post flooding.")
            
            st.markdown("#### 💸 Financial Scam & Fraud Bio Filtering")
            st.caption("Filters high-risk solicitation phrases (crypto giveaways, WhatsApp redirects, fake job recruiters).")
            
            st.markdown("#### 🖼️ Photo Reuse & Duplicate Indexing")
            st.caption("Cross-references avatar image matches across multiple unrelated handles to block imposter networks.")


# ==============================================================================
# SCREEN B & C: PROFILE ANALYSIS & RESULTS
# ==============================================================================
elif nav_selection == "🔍 Profile Analysis":
    st.title("🔍 Social Media Profile Risk Analysis")

    # 3 Input Tabs
    tab_manual, tab_json, tab_screenshot = st.tabs(["📝 Manual Input Form", "📄 JSON Payload Input", "📷 Screenshot OCR"])

    current_preset = st.session_state.form_preset_data

    # Default blank state if cleared
    p_platform = current_preset.platform.value if current_preset else PlatformEnum.INSTAGRAM.value
    p_username = current_preset.username if current_preset else ""
    p_url = current_preset.profile_url if current_preset else ""
    p_followers = current_preset.followers if current_preset else 0
    p_following = current_preset.following if current_preset else 0
    p_display_name = current_preset.display_name if current_preset else ""
    p_age = current_preset.account_age_days if current_preset else 0
    p_posts = current_preset.post_count if current_preset else 0
    p_posts_30 = current_preset.posts_last_30_days if current_preset else 0
    p_bio = current_preset.bio_text if current_preset else ""
    p_verified = current_preset.is_verified if current_preset else False
    p_ext_link = current_preset.has_external_link if current_preset else False
    p_pic = current_preset.has_profile_picture if current_preset else True
    p_img_reuse = current_preset.image_reuse_level.value if current_preset else ImageReuseEnum.UNKNOWN.value
    p_unrelated_cnt = current_preset.unrelated_image_account_count if current_preset else 0

    # --------------------------------------------------------------------------
    # TAB 1: MANUAL FORM
    # --------------------------------------------------------------------------
    with tab_manual:
        with st.form("manual_profile_form"):
            st.markdown("##### 📌 Primary Profile Metrics")
            col_core1, col_core2 = st.columns(2)

            with col_core1:
                platform_choice = st.selectbox(
                    "Platform*",
                    [p.value for p in PlatformEnum],
                    index=[p.value for p in PlatformEnum].index(p_platform)
                )
                username_val = st.text_input("Username / Handle*", value=p_username, placeholder="e.g. john_doe_official")
                profile_url_val = st.text_input("Profile URL*", value=p_url, placeholder="e.g. https://instagram.com/john_doe_official")

            with col_core2:
                followers_val = st.number_input("Followers Count*", min_value=0, value=p_followers)
                following_val = st.number_input("Following Count*", min_value=0, value=p_following)

            # Optional / Deep Analysis Expander
            with st.expander("⚙️ Additional / Optional Profile Details (Expand for deeper signals)", expanded=bool(current_preset)):
                col_m1, col_m2 = st.columns(2)

                with col_m1:
                    display_name_val = st.text_input("Display Name (Optional)", value=p_display_name)
                    account_age_val = st.number_input("Account Age in Days (Optional)", min_value=0, value=p_age)
                    posts_val = st.number_input("Total Post Count (Optional)", min_value=0, value=p_posts)
                    posts_30_val = st.number_input("Posts in Last 30 Days (Optional)", min_value=0, value=p_posts_30)

                with col_m2:
                    bio_text_val = st.text_area("Biography Text (Optional)", value=p_bio, height=100)
                    is_verified_val = st.checkbox("Verified Badge (Optional)", value=p_verified)
                    has_ext_link_val = st.checkbox("Has External Link in Bio (Optional)", value=p_ext_link)
                    has_pic_val = st.checkbox("Has Profile Picture (Optional)", value=p_pic)
                    
                    img_reuse_val = st.selectbox(
                        "Image Reuse Match Level (Optional)",
                        [r.value for r in ImageReuseEnum],
                        index=[r.value for r in ImageReuseEnum].index(p_img_reuse)
                    )
                    unrelated_img_cnt_val = st.number_input("Unrelated Accounts Using Same Image (Optional)", min_value=0, value=p_unrelated_cnt)

            submit_analysis = st.form_submit_button("🔍 Analyze Profile Risk", type="primary", use_container_width=True)

            if submit_analysis:
                if not username_val.strip():
                    st.error("Please enter a valid username.")
                else:
                    input_profile = ProfileInput(
                        platform=PlatformEnum(platform_choice),
                        profile_url=profile_url_val,
                        username=username_val,
                        display_name=display_name_val,
                        account_age_days=account_age_val,
                        followers=followers_val,
                        following=following_val,
                        post_count=posts_val,
                        posts_last_30_days=posts_30_val,
                        bio_text=bio_text_val,
                        is_verified=is_verified_val,
                        has_external_link=has_ext_link_val,
                        has_profile_picture=has_pic_val,
                        image_reuse_level=ImageReuseEnum(img_reuse_val),
                        unrelated_image_account_count=unrelated_img_cnt_val
                    )
                    with st.spinner("Executing hybrid risk analysis..."):
                        st.session_state.analysis_result = analyze_profile(input_profile)

    # --------------------------------------------------------------------------
    # TAB 2: JSON INPUT
    # --------------------------------------------------------------------------
    with tab_json:
        st.markdown("Paste profile metadata in JSON format below:")
        sample_json_obj = current_preset or PRESET_SUSPICIOUS
        sample_json_str = json.dumps(sample_json_obj.model_dump(), indent=2)
        json_input_text = st.text_area("JSON Payload", value=sample_json_str, height=220)
        
        if st.button("Parse & Analyze JSON Profile", type="primary"):
            profile_obj, err_msg = parse_json_profile(json_input_text)
            if err_msg:
                st.error(f"JSON Validation Failure: {err_msg}")
            elif profile_obj:
                with st.spinner("Analyzing profile from JSON payload..."):
                    st.session_state.analysis_result = analyze_profile(profile_obj)

    # --------------------------------------------------------------------------
    # TAB 3: SCREENSHOT OCR
    # --------------------------------------------------------------------------
    with tab_screenshot:
        st.markdown("Upload a screenshot of a social media profile (PNG, JPG, JPEG):")
        uploaded_file = st.file_uploader("Choose a profile screenshot", type=["png", "jpg", "jpeg"])

        if uploaded_file:
            st.image(uploaded_file, caption="Uploaded Profile Screenshot", use_column_width=False, width=350)
            ocr_text, ocr_ok, ocr_msg = extract_text_from_image(uploaded_file)
            
            if not ocr_ok:
                st.info(ocr_msg)
            else:
                st.success(ocr_msg)
                st.text_area("Extracted OCR Text Preview", value=ocr_text, height=120)
                
                if st.button("Auto-Fill Form from OCR Text"):
                    parsed_profile = parse_ocr_text_to_profile(ocr_text)
                    st.session_state.form_preset_data = parsed_profile
                    st.rerun()

    # --------------------------------------------------------------------------
    # RESULTS DISPLAY SECTION
    # --------------------------------------------------------------------------
    res = st.session_state.analysis_result
    if res:
        st.markdown("---")
        st.header("📊 Analysis Results & Evidence Breakdown")

        # Color and Classification Styling
        score_val = res.risk_score
        cls_val = res.classification.value

        if cls_val == RiskLevelEnum.GENUINE.value:
            card_class = "card-genuine"
            badge_color = "🟢"
        elif cls_val == RiskLevelEnum.SUSPICIOUS.value:
            card_class = "card-suspicious"
            badge_color = "🟡"
        else:
            card_class = "card-fake"
            badge_color = "🔴"

        # Risk Score Hero Banner
        c_hero1, c_hero2, c_hero3 = st.columns([1.5, 1, 1])

        with c_hero1:
            st.markdown(f"""
            <div class="{card_class}">
                <h3 style="margin:0;">{badge_color} Classification: {cls_val.upper()}</h3>
                <h1 style="font-size:3rem; margin:10px 0;">Risk Score: {score_val} / 100</h1>
                <p style="margin:0;"><strong>Assessment Confidence:</strong> {res.confidence_score * 100:.0f}% | <strong>Scoring Method:</strong> {res.scoring_method.replace('_', ' ').title()}</p>
            </div>
            """, unsafe_allow_html=True)

        with c_hero2:
            if HAS_PLOTLY:
                # Risk Score Meter Gauge
                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=score_val,
                    domain={'x': [0, 1], 'y': [0, 1]},
                    gauge={
                        'axis': {'range': [0, 100]},
                        'bar': {'color': "#dc3545" if score_val > 64 else ("#ffc107" if score_val > 34 else "#28a745")},
                        'steps': [
                            {'range': [0, 34], 'color': "rgba(40, 167, 69, 0.2)"},
                            {'range': [34, 64], 'color': "rgba(255, 193, 7, 0.2)"},
                            {'range': [64, 100], 'color': "rgba(220, 53, 69, 0.2)"}
                        ]
                    }
                ))
                fig_gauge.update_layout(height=180, margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_gauge, use_container_width=True)
            else:
                st.markdown("### Risk Level Meter")
                st.progress(float(score_val / 100.0))
                st.caption(f"Risk Score: {score_val} / 100")

        with c_hero3:
            st.markdown("### Quick Actions")
            if st.button("🚩 File Incident Report", type="primary", use_container_width=True):
                st.session_state.report_prefill_profile = res.input_profile
                st.session_state.report_evidence_snapshot = res.model_dump()
                st.sidebar.radio("Navigation Menu", ["🚩 Report Profile"])
                st.rerun()

            json_bytes = json.dumps(res.model_dump(), indent=2).encode("utf-8")
            st.download_button(
                "📥 Download JSON Analysis",
                data=json_bytes,
                file_name=f"analysis_{res.input_profile.username}.json",
                mime="application/json",
                use_container_width=True
            )

        # Plain Language Summary
        st.info(f"**Executive Summary:** {res.summary}")

        # Category Score Radar / Bar Chart
        st.markdown("### 📈 Indicator Category Score Breakdown")
        cat_data = [
            {"Category": cat_name, "Score": c_obj.score, "Max": c_obj.max_possible, "Percentage": c_obj.percentage}
            for cat_name, c_obj in res.category_scores.items()
        ]
        df_cat = pd.DataFrame(cat_data)
        st.dataframe(df_cat, use_container_width=True, hide_index=True)

        # Detailed Evidence Cards
        st.markdown("### 🔎 Detected Red Flags & Evidence Cards")

        if not res.triggered_rules:
            st.success("No negative risk indicators were triggered for this profile.")
        else:
            for rule in res.triggered_rules:
                sev_style = f"sev-{rule.severity.value.lower()}"
                with st.expander(f"🚩 [{rule.severity.value} Risk] {rule.title} (+{rule.score_delta} pts)", expanded=True):
                    st.markdown(f"**Category:** `{rule.category}`")
                    st.markdown(f"**Explanation:** {rule.explanation}")
                    st.markdown(f"**Actionable Recommendation:** {rule.recommendation}")

        # Positive Authenticity Signals
        st.markdown("### 🟢 Positive Authenticity Signals")
        if not res.positive_signals:
            st.warning("No positive authenticity signals were triggered.")
        else:
            for pos in res.positive_signals:
                with st.expander(f"🟢 [Positive Boost] {pos.title} ({pos.score_delta} pts)", expanded=True):
                    st.markdown(f"**Explanation:** {pos.explanation}")
                    st.markdown(f"**Trust Impact:** {pos.recommendation}")

        # Technical Limitations & Guidance
        col_lim1, col_lim2 = st.columns(2)
        with col_lim1:
            st.markdown("### ⚠️ System Limitations")
            for lim in res.limitations:
                st.markdown(f"- {lim}")

        with col_lim2:
            st.markdown("### 🛡️ Recommended Next Steps")
            for rec in res.recommendations:
                st.markdown(f"- {rec}")


# ==============================================================================
# SCREEN D: REPORT PROFILE
# ==============================================================================
elif nav_selection == "🚩 Report Profile":
    st.title("🚩 Local Fake Profile Incident Reporting Workflow")
    st.caption("File an evidence-backed incident report to store in local SQLite storage.")

    prefill = st.session_state.report_prefill_profile or PRESET_SUSPICIOUS
    evidence_snap = getattr(st.session_state, "report_evidence_snapshot", None)

    st.markdown("""
    > **Local Hackathon Prototype Note:** Submitted reports are stored safely in a local SQLite database (`data/fake_profiles.db`).
    > No automatic report or message is sent to external social media platforms.
    """)

    with st.form("report_submission_form"):
        r_col1, r_col2 = st.columns(2)

        with r_col1:
            r_platform = st.selectbox(
                "Target Platform*",
                [p.value for p in PlatformEnum],
                index=[p.value for p in PlatformEnum].index(prefill.platform.value)
            )
            r_username = st.text_input("Reported Username / Handle*", value=prefill.username)
            r_profile_url = st.text_input("Target Profile URL", value=prefill.profile_url)
            r_reason = st.selectbox("Reason for Report*", [r.value for r in ReportReasonEnum])

        with r_col2:
            r_reporter_name = st.text_input("Reporter Name (Optional)", value="")
            r_reporter_email = st.text_input("Reporter Email (Optional)", value="")
            r_description = st.text_area("Detailed Description of Suspicious Activity*", value="", height=100, placeholder="Explain why you suspect this account of impersonation, fraud, or bot activity...")

        r_consent = st.checkbox("I confirm that this report is submitted in good faith based on observable profile evidence.*")

        btn_submit_report = st.form_submit_button("🚩 Submit Local Incident Report", type="primary", use_container_width=True)

        if btn_submit_report:
            if not r_username.strip():
                st.error("Please specify a target username.")
            elif len(r_description.strip()) < 10:
                st.error("Please provide a detailed description (at least 10 characters).")
            elif not r_consent:
                st.error("You must check the consent confirmation box before submitting.")
            else:
                report_input = ReportInput(
                    platform=PlatformEnum(r_platform),
                    profile_url=r_profile_url,
                    username=r_username,
                    reason=ReportReasonEnum(r_reason),
                    description=r_description,
                    reporter_name=r_reporter_name,
                    reporter_email=r_reporter_email,
                    evidence_snapshot=evidence_snap,
                    user_consent=r_consent
                )
                success, r_id, msg = submit_report(report_input)
                if success:
                    st.balloons()
                    st.success(f"🎉 {msg}")
                    st.info(f"Report ID `{r_id}` saved in local database.")
                else:
                    st.error(msg)


# ==============================================================================
# SCREEN E: REPORTS DATABASE
# ==============================================================================
elif nav_selection == "📊 Reports Database":
    st.title("📊 Submitted Incident Reports Database")
    st.caption("Inspect, filter, and export incident reports saved in local SQLite storage.")

    # Filter Bar
    f_col1, f_col2, f_col3, f_col4 = st.columns(4)
    with f_col1:
        filter_platform = st.selectbox("Filter Platform", ["All"] + [p.value for p in PlatformEnum])
    with f_col2:
        filter_reason = st.selectbox("Filter Reason", ["All"] + [r.value for r in ReportReasonEnum])
    with f_col3:
        filter_status = st.selectbox("Filter Status", ["All", "Submitted", "Under Review", "Resolved"])
    with f_col4:
        st.write("") # Alignment spacing
        if st.button("🔄 Refresh Database", use_container_width=True):
            st.rerun()

    reports_list = get_all_reports(filter_platform, filter_reason, filter_status)

    if not reports_list:
        st.info("No incident reports found matching the selected filters.")
    else:
        st.markdown(f"**Total Reports Found:** `{len(reports_list)}`")

        # Table data formatting
        table_data = []
        for r in reports_list:
            table_data.append({
                "Report ID": r.report_id,
                "Platform": r.platform,
                "Username": r.username,
                "Reason": r.reason,
                "Status": r.status,
                "Created At (UTC)": r.created_at_utc
            })
        df_reports = pd.DataFrame(table_data)
        st.dataframe(df_reports, use_container_width=True, hide_index=True)

        # Export Options
        exp_col1, exp_col2 = st.columns(2)
        with exp_col1:
            csv_str = export_reports_csv(reports_list)
            st.download_button(
                "📥 Export Reports to CSV",
                data=csv_str,
                file_name="fake_profile_reports.csv",
                mime="text/csv",
                use_container_width=True
            )
        with exp_col2:
            json_str = export_reports_json(reports_list)
            st.download_button(
                "📥 Export Reports to JSON",
                data=json_str,
                file_name="fake_profile_reports.json",
                mime="application/json",
                use_container_width=True
            )

        st.markdown("---")
        st.subheader("🔍 Inspect Report Detail")
        report_ids_list = [r.report_id for r in reports_list]
        selected_rid = st.selectbox("Select Report ID to View Details", report_ids_list)

        if selected_rid:
            selected_record = next((r for r in reports_list if r.report_id == selected_rid), None)
            if selected_record:
                st.markdown(f"### Report Details: `{selected_record.report_id}`")
                st.json(selected_record.model_dump())


# ==============================================================================
# SCREEN F: MODEL & RULES STATUS
# ==============================================================================
elif nav_selection == "🤖 Model & Rules Status":
    st.title("🤖 Detection Engine & ML Model Status")
    st.caption("Inspect parameters of the 70/30 hybrid scoring engine and baseline ML classifier.")

    col_m1, col_m2 = st.columns(2)

    with col_m1:
        st.markdown("### ⚙️ Engine Weights & Thresholds")
        st.json({
            "rules_weight": RULES_WEIGHT,
            "ml_weight": ML_WEIGHT,
            "low_risk_max": LOW_RISK_MAX,
            "medium_risk_max": MEDIUM_RISK_MAX,
            "high_risk_range": "65 to 100"
        })

        if st.button("🏋️ Re-Train ML Classifier Model Now", type="primary"):
            with st.spinner("Training Random Forest pipeline on synthetic sample dataset..."):
                try:
                    pipeline, metrics = train_model()
                    st.success("Model successfully trained and saved!")
                    st.json(metrics)
                except Exception as e:
                    st.error(f"Training failed: {str(e)}")

    with col_m2:
        st.markdown("### 📦 Active Model Artifact Inspection")
        loaded_model = load_model_if_trusted()
        if loaded_model:
            st.success("✅ Trained ML Model Artifact (`models/fake_profile_model.joblib`) is active.")
            st.info("System operating in **Hybrid Mode (70% Rules + 30% ML)**.")
        else:
            st.warning("⚠️ No trained ML model found.")
            st.info("System operating in **Rules-Only Demo Mode (100% Rules)**.")

"""
Streamlit Web Application for AI-Based Fake Social Media Profile Detection & Reporting System (SIH1364).
Provides interactive cybersecurity risk assessment, explainable evidence breakdown, and local report logging.

pip install virtualenv
virtualenv env 
.\env\scripts\activate.ps1
pip install flask
pip install -r requirements.txt
streamlit run app.py
"""
