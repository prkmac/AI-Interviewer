"""Blue-and-white SaaS Login and Sign Up views for AI Interviewer."""

import html
from pathlib import Path
import streamlit as st
from auth import authenticate_user, create_session, get_demo_user, register_user
from ui_icons import brand_logo_img, icon_check

AUTH_CSS_PATH = Path(__file__).with_name("auth_styles.css")
DARK_CSS_PATH = Path(__file__).with_name("dark_theme.css")

BRAND_ICON_SVG = brand_logo_img(22)
CHECK_ICON_SVG = icon_check()


def _with_theme(href: str, theme: str) -> str:
    if theme != "dark":
        return href
    sep = "&" if "?" in href else "?"
    return f"{href}{sep}theme=dark"


def _enter_demo_mode() -> None:
    """Activate one-click demo mode and navigate directly to the interview app."""
    if "session" in st.query_params:
        del st.query_params["session"]
    st.query_params["demo"] = "1"
    st.query_params["view"] = "interview"
    st.session_state["auth_user"] = get_demo_user()
    st.rerun()


def _enter_user_session(user: dict) -> None:
    """Create a persistent session token for an authenticated user and open the app."""
    token = create_session(user["id"])
    if "demo" in st.query_params:
        del st.query_params["demo"]
    st.query_params["session"] = token
    st.query_params["view"] = "interview"
    st.session_state["auth_user"] = user
    st.rerun()


def _render_auth_navbar(
    session_token: str | None = None,
    is_demo: bool = False,
    theme: str = "light",
) -> None:
    if is_demo:
        home_href = _with_theme("?view=landing&demo=1", theme)
    elif session_token:
        home_href = _with_theme(f"?view=landing&session={html.escape(session_token)}", theme)
    else:
        home_href = _with_theme("?", theme)
    demo_href = _with_theme("?view=demo", theme)

    st.html(
        f"""
        <header class="ai-auth-nav">
            <div class="ai-auth-nav-inner">
                <a href="{home_href}" target="_self" class="ai-auth-brand">
                    <span class="ai-auth-brand-mark">{BRAND_ICON_SVG}</span>
                    <span>AI Interviewer</span>
                </a>
                <div class="ai-auth-nav-actions">
                    <a href="{home_href}" target="_self" class="ai-auth-back-link">&larr; Back to Home</a>
                    <a href="{demo_href}" target="_self" class="ai-auth-demo-pill">Try Demo &rarr;</a>
                </div>
            </div>
        </header>
        """
    )


def _render_info_panel(mode: str) -> None:
    if mode == "signup":
        eyebrow = "CREATE YOUR ACCOUNT"
        title = "Start preparing with clarity and confidence."
        desc = (
            "Create a free student account to practice resume-tailored AI interviews, "
            "review answer-by-answer feedback, and discover your next portfolio project."
        )
    else:
        eyebrow = "AI INTERVIEWER ACCOUNT"
        title = "Practice smarter. Walk into every interview prepared."
        desc = (
            "Sign in to launch your 5-minute AI interview session in Video or Text mode "
            "and receive a personalized readiness scorecard."
        )

    items = [
        "5-minute AI-powered interviews tailored to your role",
        "Resume-based questioning with skill gap analysis",
        "Answer-level scorecard plus one recommended project",
    ]
    checklist_html = "".join(
        f'<div class="ai-auth-check-item">'
        f'<span class="ai-auth-check-icon">{CHECK_ICON_SVG}</span>'
        f"<span>{item}</span>"
        f"</div>"
        for item in items
    )

    st.html(
        f"""
        <div class="ai-auth-info-panel">
            <div>
                <div class="ai-auth-eyebrow">
                    <span class="ai-auth-eyebrow-dot"></span>
                    <span>{eyebrow}</span>
                </div>
                <h1 class="ai-auth-info-title">{title}</h1>
                <p class="ai-auth-info-desc">{desc}</p>
                <div class="ai-auth-checklist">{checklist_html}</div>
            </div>
            <div class="ai-auth-hr-box">
                <div class="ai-auth-hr-label">Evaluating as HR or Reviewer?</div>
                <p class="ai-auth-hr-text">
                    Use the <strong>Try Demo</strong> button to open and test the complete
                    AI Interviewer workflow in one click without creating an account.
                </p>
            </div>
        </div>
        """
    )


def _render_alert(message: str | None, kind: str = "error") -> None:
    if not message:
        return
    safe_msg = html.escape(message)
    st.html(f'<div class="ai-auth-alert ai-auth-alert-{kind}">{safe_msg}</div>')


def _render_active_session_card(
    auth_user: dict,
    session_token: str | None,
    is_demo: bool,
    theme: str = "light",
) -> None:
    name = html.escape(auth_user.get("full_name") or "User")
    email = html.escape(auth_user.get("email") or "")
    if is_demo:
        dashboard_href = _with_theme("?view=interview&demo=1", theme)
        logout_href = _with_theme("?view=logout", theme)
        badge = "Demo Session Active"
    else:
        dashboard_href = _with_theme(f"?view=interview&session={html.escape(session_token or '')}", theme)
        logout_href = _with_theme(f"?view=logout&session={html.escape(session_token or '')}", theme)
        badge = "Signed In"

    st.html(
        f"""
        <h2 class="ai-auth-card-title">{badge}</h2>
        <p class="ai-auth-card-sub">
            Your session is active and ready to enter the interview dashboard.
        </p>
        <div class="ai-session-box">
            <div class="ai-session-name">{name}</div>
            <div class="ai-session-email">{email}</div>
        </div>
        <div class="ai-session-actions">
            <a href="{dashboard_href}" target="_self" class="ai-btn-link-primary">
                Go to Dashboard &rarr;
            </a>
            <a href="{logout_href}" target="_self" class="ai-btn-link-secondary">
                Sign Out
            </a>
        </div>
        """
    )


def _render_login_card(notice: str | None = None, theme: str = "light") -> None:
    login_href = _with_theme("?view=login", theme)
    signup_href = _with_theme("?view=signup", theme)
    st.html(
        f"""
        <div class="ai-auth-tabs">
            <a href="{login_href}" target="_self" class="ai-auth-tab ai-active">Sign In</a>
            <a href="{signup_href}" target="_self" class="ai-auth-tab">Create Account</a>
        </div>
        <h2 class="ai-auth-card-title">Welcome back</h2>
        <p class="ai-auth-card-sub">
            Sign in with your registered email and password to open your dashboard.
        </p>
        """
    )

    error_msg = st.session_state.pop("auth_login_error", None)
    if error_msg:
        _render_alert(error_msg, "error")
    elif notice:
        _render_alert(notice, "info")

    with st.form("login_form", border=False):
        email = st.text_input(
            "Email address",
            key="login_email",
            placeholder="you@example.com",
        )
        password = st.text_input(
            "Password",
            type="password",
            key="login_password",
            placeholder="Enter your password",
        )
        submitted = st.form_submit_button(
            "Sign In →",
            type="primary",
            width="stretch",
        )

    if submitted:
        ok, msg, user = authenticate_user(email, password)
        if ok and user is not None:
            _enter_user_session(user)
        else:
            st.session_state["auth_login_error"] = msg
            st.rerun()

    st.html('<div class="ai-auth-divider">or</div>')

    if st.button(
        "Try Demo — One-Click HR Access",
        key="auth_demo_btn",
        width="stretch",
    ):
        _enter_demo_mode()

    st.html(
        f"""
        <div class="ai-auth-card-footer">
            Don't have an account?
            <a href="{signup_href}" target="_self">Create an account &rarr;</a>
        </div>
        """
    )


def _render_signup_card(theme: str = "light") -> None:
    login_href = _with_theme("?view=login", theme)
    signup_href = _with_theme("?view=signup", theme)
    st.html(
        f"""
        <div class="ai-auth-tabs">
            <a href="{login_href}" target="_self" class="ai-auth-tab">Sign In</a>
            <a href="{signup_href}" target="_self" class="ai-auth-tab ai-active">Create Account</a>
        </div>
        <h2 class="ai-auth-card-title">Create your account</h2>
        <p class="ai-auth-card-sub">
            Register with your email and a secure password to access AI Interviewer.
        </p>
        """
    )

    error_msg = st.session_state.pop("auth_signup_error", None)
    if error_msg:
        _render_alert(error_msg, "error")

    with st.form("signup_form", border=False):
        full_name = st.text_input(
            "Full name",
            key="signup_name",
            placeholder="Alex Morgan",
        )
        email = st.text_input(
            "Email address",
            key="signup_email",
            placeholder="you@example.com",
        )
        password = st.text_input(
            "Password",
            type="password",
            key="signup_password",
            placeholder="At least 8 characters",
        )
        st.html(
            '<p class="ai-auth-hint">Use at least 8 characters with both letters and numbers.</p>'
        )
        confirm_password = st.text_input(
            "Confirm password",
            type="password",
            key="signup_confirm",
            placeholder="Re-enter your password",
        )
        submitted = st.form_submit_button(
            "Create Account →",
            type="primary",
            width="stretch",
        )

    if submitted:
        ok, msg, user = register_user(full_name, email, password, confirm_password)
        if ok and user is not None:
            _enter_user_session(user)
        else:
            st.session_state["auth_signup_error"] = msg
            st.rerun()

    st.html('<div class="ai-auth-divider">or</div>')

    if st.button(
        "Try Demo — One-Click HR Access",
        key="auth_demo_signup_btn",
        width="stretch",
    ):
        _enter_demo_mode()

    st.html(
        f"""
        <div class="ai-auth-card-footer">
            Already have an account?
            <a href="{login_href}" target="_self">Sign in &rarr;</a>
        </div>
        """
    )


def render_auth_page(
    mode: str = "login",
    notice: str | None = None,
    auth_user: dict | None = None,
    session_token: str | None = None,
    is_demo: bool = False,
    theme: str = "light",
) -> None:
    """Render the Login or Sign Up page in the blue-and-white SaaS style."""
    css = AUTH_CSS_PATH.read_text(encoding="utf-8")
    if theme == "dark" and DARK_CSS_PATH.exists():
        css = f"{css}\n{DARK_CSS_PATH.read_text(encoding='utf-8')}"
    st.html(f"<style>{css}</style>")
    _render_auth_navbar(session_token=session_token, is_demo=is_demo, theme=theme)

    with st.container(key="auth_shell"):
        with st.container(horizontal=True, horizontal_alignment="right"):
            toggle_label = "Light Mode" if theme == "dark" else "Dark Mode"
            toggle_icon = ":material/light_mode:" if theme == "dark" else ":material/dark_mode:"
            if st.button(toggle_label, icon=toggle_icon, key="auth_theme_btn"):
                if theme == "dark":
                    st.query_params.pop("theme", None)
                else:
                    st.query_params["theme"] = "dark"
                st.rerun()

        col_info, col_card = st.columns([1.0, 1.05])
        with col_info:
            _render_info_panel(mode)
        with col_card:
            with st.container(key="auth_card", border=True):
                if auth_user is not None:
                    _render_active_session_card(auth_user, session_token, is_demo, theme=theme)
                elif mode == "signup":
                    _render_signup_card(theme=theme)
                else:
                    _render_login_card(notice=notice, theme=theme)
