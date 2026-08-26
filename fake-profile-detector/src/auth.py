"""
Authentication module for TEZ SHIELD (Fake Profile Detector).
"""

import os
import streamlit as st

# Default credentials (can be overridden via environment variables)
DEFAULT_USERNAME = os.getenv("APP_USERNAME", "tejas")
DEFAULT_PASSWORD = os.getenv("APP_PASSWORD", "tejas123")


def check_credentials(username: str, password: str) -> bool:
    """Validate username and password against configured credentials."""
    if not username or not password:
        return False
    return (
        username.strip() == DEFAULT_USERNAME
        and password.strip() == DEFAULT_PASSWORD
    )


def logout_user():
    """Clear authentication state and reset session state."""
    st.session_state["authenticated"] = False
    st.session_state["logged_user"] = None
    st.rerun()


def render_login_screen():
    """Render Rich Amethyst & Gold login screen (No light color, no dark navy, no blue, no white)."""
    st.markdown("""
    <div style="max-width: 440px; margin: 40px auto 20px auto; background: #5B21B6; padding: 40px 35px; border-radius: 20px; border: 2px solid #7C3AED; box-shadow: 0 10px 35px rgba(59, 7, 100, 0.4); text-align: center;">
        <div style="display: inline-flex; align-items: center; justify-content: center; width: 68px; height: 68px; background: #4C1D95; border-radius: 18px; border: 2px solid #7C3AED; margin-bottom: 18px;">
            <img src="https://img.icons8.com/color/96/000000/shield.png" width="44"/>
        </div>
        <h1 style="color: #F3E8FF; margin: 0; font-size: 1.9rem; font-weight: 900; font-family: 'Inter', sans-serif; letter-spacing: -0.5px;">TEZ SHIELD</h1>
        <div style="color: #FBBF24; font-size: 0.82rem; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; margin-top: 6px; margin-bottom: 25px;">AI Profile Security Engine</div>
    </div>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1, 2, 1])

    with col:
        with st.form("login_form", clear_on_submit=False):
            st.markdown("<h3 style='color:#F3E8FF; text-align:center; margin-bottom:20px; font-size: 1.15rem; font-weight: 800;'>Sign In to Workspace</h3>", unsafe_allow_html=True)
            
            username_input = st.text_input("Username", placeholder="Enter username...", key="login_username")
            password_input = st.text_input("Password", type="password", placeholder="Enter password...", key="login_password")
            
            submitted = st.form_submit_button("🔑 Sign In", type="primary", use_container_width=True)

            if submitted:
                if check_credentials(username_input, password_input):
                    st.session_state["authenticated"] = True
                    st.session_state["logged_user"] = username_input.strip()
                    st.success("✅ Authentication successful! Access granted.")
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials. Please verify username and password.")


def render_user_sidebar_status():
    """Render user badge and logout button in sidebar."""
    if st.session_state.get("authenticated", False):
        logged_user = st.session_state.get("logged_user", "tejas")
        st.sidebar.markdown(f"""
        <div style="background: #4C1D95; padding: 14px 16px; border-radius: 14px; border: 2px solid #7C3AED; margin-top: 10px; margin-bottom: 12px; box-shadow: 0 4px 12px rgba(46, 16, 101, 0.3);">
            <div style="color: #DDD6FE; font-size: 0.75rem; text-transform: uppercase; font-weight: 800; letter-spacing: 0.5px;">ACTIVE USER</div>
            <div style="color: #FBBF24; font-weight: 900; font-size: 1.05rem; margin-top: 3px; display: flex; align-items: center; gap: 8px;">
                <span style="display:inline-block; width:10px; height:10px; background-color:#34D399; border-radius:50%;"></span>
                👤 {logged_user}
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.sidebar.button("🚪 Log Out", key="sidebar_logout_btn", use_container_width=True):
            logout_user()


def require_authentication():
    """Enforce authentication check. Stops execution if unauthenticated."""
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False

    if not st.session_state["authenticated"]:
        render_login_screen()
        st.stop()
