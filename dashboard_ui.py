"""Dashboard presentation helpers: top bar, MAC identity card, and typing effect."""

import base64
import html
from pathlib import Path
import time
import streamlit as st
from ui_icons import brand_logo_img, icon_clock, icon_home, icon_logout, icon_reset
from utils import ERRORS

DASH_CSS_PATH = Path(__file__).with_name("dashboard_styles.css")
DARK_CSS_PATH = Path(__file__).with_name("dark_theme.css")
MAC_AVATAR_PATH = Path(__file__).with_name("assets") / "mac_avatar.jpg"


def _with_theme(href: str, theme: str) -> str:
    if theme != "dark":
        return href
    sep = "&" if "?" in href else "?"
    return f"{href}{sep}theme=dark"

STEP_STAGES = [
    ("name", "1. Profile"),
    ("role", "2. Role"),
    ("resume", "3. Resume"),
    ("choose", "4. Mode"),
    ("interview", "5. Interview"),
    ("scorecard", "6. Scorecard"),
]


@st.cache_data
def _load_mac_avatar_data_uri() -> str | None:
    if not MAC_AVATAR_PATH.exists():
        return None
    raw = MAC_AVATAR_PATH.read_bytes()
    encoded = base64.b64encode(raw).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def get_mac_chat_avatar() -> str:
    """Return the file path for MAC's realistic portrait avatar (or clean fallback)."""
    if MAC_AVATAR_PATH.exists():
        return str(MAC_AVATAR_PATH)
    return ":material/person:"


def inject_dashboard_styles(theme: str = "light") -> None:
    """Inject the unified blue-and-white SaaS dashboard CSS (and dark overrides if enabled)."""
    css = DASH_CSS_PATH.read_text(encoding="utf-8")
    if theme == "dark" and DARK_CSS_PATH.exists():
        css = f"{css}\n{DARK_CSS_PATH.read_text(encoding='utf-8')}"
    st.html(f"<style>{css}</style>")


def render_dashboard_theme_toggle(theme: str = "light") -> None:
    """Render an in-session theme toggle button without resetting interview progress."""
    with st.container(horizontal=True, horizontal_alignment="right"):
        label = "Light Mode" if theme == "dark" else "Dark Mode"
        icon = ":material/light_mode:" if theme == "dark" else ":material/dark_mode:"
        if st.button(label, icon=icon, key="dash_theme_btn"):
            if theme == "dark":
                st.query_params.pop("theme", None)
            else:
                st.query_params["theme"] = "dark"
            st.rerun()


def render_dashboard_topbar(
    auth_user: dict | None,
    session_token: str | None,
    is_demo: bool,
    step: str,
    theme: str = "light",
) -> None:
    """Render the sticky top navigation bar with account, home, and reset controls."""
    if is_demo:
        home_href = _with_theme("?view=landing&demo=1", theme)
        reset_href = _with_theme("?view=interview&demo=1&reset=1", theme)
        logout_href = _with_theme("?view=logout", theme)
        account_label = "Demo Mode"
    elif session_token:
        safe_tok = html.escape(session_token)
        home_href = _with_theme(f"?view=landing&session={safe_tok}", theme)
        reset_href = _with_theme(f"?view=interview&session={safe_tok}&reset=1", theme)
        logout_href = _with_theme(f"?view=logout&session={safe_tok}", theme)
        raw_name = (auth_user or {}).get("full_name") or "Account"
        account_label = html.escape(raw_name.split()[0])
    else:
        home_href = _with_theme("?", theme)
        reset_href = _with_theme("?view=interview&reset=1", theme)
        logout_href = _with_theme("?view=logout", theme)
        account_label = "Account"

    is_dark = theme == "dark"
    home_svg = icon_home(color="#CBD5E1" if is_dark else "#475569")
    logout_svg = icon_logout(color="#CBD5E1" if is_dark else "#475569")
    reset_svg = icon_reset(color="#93C5FD" if is_dark else "#2563EB")

    reset_btn_html = (
        f'<a href="{reset_href}" target="_self" class="ai-dash-nav-btn ai-dash-nav-btn-reset">'
        f"{reset_svg}<span>Start Over</span></a>"
        if step != "name"
        else ""
    )

    st.html(
        f"""
        <header class="ai-dash-nav">
            <div class="ai-dash-nav-inner">
                <div class="ai-dash-brand-wrap">
                    <a href="{home_href}" target="_self" class="ai-dash-brand">
                        <span class="ai-dash-brand-mark">{brand_logo_img(22)}</span>
                        <span>AI Interviewer</span>
                    </a>
                    <span class="ai-dash-studio-badge">Interview Studio</span>
                </div>
                <div class="ai-dash-nav-actions">
                    <span class="ai-dash-user-chip">
                        <span class="ai-dash-user-dot"></span>
                        <span>{account_label}</span>
                    </span>
                    {reset_btn_html}
                    <a href="{home_href}" target="_self" class="ai-dash-nav-btn">
                        {home_svg}<span>Home</span>
                    </a>
                    <a href="{logout_href}" target="_self" class="ai-dash-nav-btn">
                        {logout_svg}<span>Sign Out</span>
                    </a>
                </div>
            </div>
        </header>
        """
    )


def _stage_index(step: str) -> int:
    mapping = {
        "name": 0,
        "role": 1,
        "resume": 2,
        "choose": 3,
        "video": 4,
        "text": 4,
        "scoring": 4,
        "scorecard": 5,
    }
    return mapping.get(step, 0)


def render_mac_header(step: str, minutes_left) -> None:
    """Render MAC's interviewer profile banner, minutes status, and step progress strip."""
    avatar_uri = _load_mac_avatar_data_uri()
    avatar_html = (
        f'<img src="{avatar_uri}" alt="MAC AI Interviewer" class="ai-mac-avatar-img">'
        if avatar_uri
        else '<span class="ai-mac-avatar-fallback">MC</span>'
    )

    if minutes_left is None:
        minutes_text = "Avatar minutes: unknown"
    else:
        minutes_text = f"Free avatar minutes left: {minutes_left}"

    active_idx = _stage_index(step)
    pills_html = "".join(
        f'<div class="ai-step-pill '
        f'{"ai-step-done" if i < active_idx else "ai-step-active" if i == active_idx else ""}">'
        f"{label}</div>"
        for i, (_, label) in enumerate(STEP_STAGES)
    )

    clock_svg = icon_clock(
        color="#60A5FA" if st.query_params.get("theme") == "dark" else "#2563EB"
    )
    st.html(
        f"""
        <div class="ai-mac-header-card">
            <div class="ai-mac-header-top">
                <div class="ai-mac-identity">
                    {avatar_html}
                    <div>
                        <div class="ai-mac-name-row">
                            <span class="ai-mac-title">MAC</span>
                            <span class="ai-mac-status-pill">
                                <span class="ai-mac-status-dot"></span>
                                <span>AI Interviewer</span>
                            </span>
                        </div>
                        <div class="ai-mac-subtitle">
                            Structured 5-minute interview &amp; personalized readiness scorecard
                        </div>
                    </div>
                </div>
                <div class="ai-minutes-badge">
                    {clock_svg}
                    <span>{html.escape(minutes_text)}</span>
                </div>
            </div>
            <div class="ai-step-strip">{pills_html}</div>
        </div>
        """
    )

    if minutes_left is not None and minutes_left < 2:
        st.warning(ERRORS["E9"], icon=":material/warning:")


def _stream_words(text: str):
    words = text.split(" ")
    for idx, word in enumerate(words):
        yield word + (" " if idx < len(words) - 1 else "")
        time.sleep(0.028)


def render_chat_messages(chat: list[dict], candidate_name: str = "") -> None:
    """Render chat history with MAC's portrait avatar and typing effect for new replies."""
    pending = st.session_state.pop("typing_pending", 0)
    animate_from = len(chat) - pending if pending else len(chat)
    mac_avatar = get_mac_chat_avatar()
    user_label = html.escape(candidate_name) if candidate_name else "You"

    for idx, msg in enumerate(chat):
        is_mac = msg["who"] == "assistant"
        avatar = mac_avatar if is_mac else ":material/person:"

        if is_mac and idx >= animate_from:
            with st.chat_message("assistant", avatar=avatar):
                slot = st.empty()
                slot.html(
                    '<div class="ai-typing-wrap">'
                    '<div class="ai-chat-sender">MAC <span class="ai-chat-role-tag">AI Interviewer</span></div>'
                    '<div class="ai-typing-row">'
                    "<span>MAC is typing</span>"
                    '<span class="ai-typing-dots"><span></span><span></span><span></span></span>'
                    "</div>"
                    "</div>"
                )
                time.sleep(1.15)
                with slot.container():
                    st.html(
                        '<div class="ai-chat-sender">MAC <span class="ai-chat-role-tag">AI Interviewer</span></div>'
                    )
                    st.write_stream(_stream_words(msg["text"]))
        else:
            with st.chat_message(msg["who"], avatar=avatar):
                if is_mac:
                    st.html(
                        '<div class="ai-chat-sender">MAC <span class="ai-chat-role-tag">AI Interviewer</span></div>'
                    )
                else:
                    st.html(
                        f'<div class="ai-chat-sender ai-chat-sender-user">{user_label}</div>'
                    )
                st.write(msg["text"])
