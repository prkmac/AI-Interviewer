"""Modular SaaS landing page for AI Interviewer."""

import html
from pathlib import Path
import streamlit as st
from ui_icons import (
    brand_logo_img,
    icon_chart,
    icon_check_circle,
    icon_clock,
    icon_compass,
    icon_cpu,
    icon_file_text,
    icon_layers,
    icon_menu,
    icon_message,
    icon_moon,
    icon_sun,
    icon_target,
    icon_upload,
    icon_video,
)

DASHBOARD_HREF = "?view=interview"
LOGIN_HREF = "?view=login"
SIGNUP_HREF = "?view=signup"
DEMO_HREF = "?view=demo"
CSS_PATH = Path(__file__).with_name("landing_styles.css")
DARK_CSS_PATH = Path(__file__).with_name("dark_theme.css")

# DOMPurify-safe vector icon registry rendered via base64 SVG <img> tags.
ICONS = {
    "brand": brand_logo_img(22),
    "menu": icon_menu(),
    "clock": icon_clock(),
    "file_text": icon_file_text(),
    "check_circle": icon_check_circle(),
    "check_circle_green": icon_check_circle(color="#16A34A"),
    "video": icon_video(),
    "message": icon_message(),
    "chart": icon_chart(),
    "layers": icon_layers(),
    "compass": icon_compass(),
    "target": icon_target(),
    "upload": icon_upload(),
    "cpu": icon_cpu(),
}


def _brand_logo_html() -> str:
    return (
        f'<a href="#home" class="ai-brand">'
        f'<span class="ai-brand-mark">{ICONS["brand"]}</span>'
        f'<span>AI Interviewer</span>'
        f"</a>"
    )


def _with_theme(href: str, theme: str) -> str:
    if theme != "dark":
        return href
    sep = "&" if "?" in href else "?"
    return f"{href}{sep}theme=dark"


def _build_dashboard_href(
    session_token: str | None = None,
    is_demo: bool = False,
    theme: str = "light",
) -> str:
    if is_demo:
        base = "?view=interview&demo=1"
    elif session_token:
        base = f"?view=interview&session={html.escape(session_token)}"
    else:
        base = DASHBOARD_HREF
    return _with_theme(base, theme)


def _build_logout_href(session_token: str | None = None, theme: str = "light") -> str:
    base = f"?view=logout&session={html.escape(session_token)}" if session_token else "?view=logout"
    return _with_theme(base, theme)


def _build_theme_toggle_href(
    session_token: str | None = None,
    is_demo: bool = False,
    theme: str = "light",
) -> str:
    target_theme = "light" if theme == "dark" else "dark"
    params = [f"theme={target_theme}"]
    if is_demo:
        params.append("demo=1")
    elif session_token:
        params.append(f"session={html.escape(session_token)}")
    return "?" + "&".join(params)


def _header_section(
    auth_user: dict | None = None,
    session_token: str | None = None,
    is_demo: bool = False,
    theme: str = "light",
) -> str:
    dashboard_href = _build_dashboard_href(session_token, is_demo, theme)
    login_href = _with_theme(LOGIN_HREF, theme)
    signup_href = _with_theme(SIGNUP_HREF, theme)
    demo_href = _with_theme(DEMO_HREF, theme)
    toggle_href = _build_theme_toggle_href(session_token, is_demo, theme)

    is_dark = theme == "dark"
    toggle_icon = icon_sun() if is_dark else icon_moon()
    toggle_label = "Switch to light mode" if is_dark else "Switch to dark mode"
    menu_icon = icon_menu(color="#F8FAFC" if is_dark else "#102A56")

    if auth_user is not None:
        raw_name = auth_user.get("full_name") or "User"
        short_name = html.escape("Demo Mode" if is_demo else raw_name.split()[0])
        logout_href = _build_logout_href(session_token, theme)
        desktop_actions = (
            f'<div class="ai-nav-actions">'
            f'<a href="{toggle_href}" target="_self" class="ai-theme-toggle" '
            f'title="{toggle_label}" aria-label="{toggle_label}">{toggle_icon}</a>'
            f'<span class="ai-user-pill"><span class="ai-user-pill-dot"></span>{short_name}</span>'
            f'<a href="{logout_href}" target="_self" class="ai-nav-link">Sign Out</a>'
            f'<a href="{dashboard_href}" target="_self" class="ai-btn ai-btn-primary ai-btn-sm">'
            f"Go to Dashboard &rarr;</a>"
            f"</div>"
        )
        mobile_actions = (
            f'<a href="{logout_href}" target="_self" class="ai-nav-link">Sign Out ({short_name})</a>'
            f'<a href="{dashboard_href}" target="_self" class="ai-btn ai-btn-primary">'
            f"Go to Dashboard &rarr;</a>"
        )
    else:
        desktop_actions = (
            f'<div class="ai-nav-actions">'
            f'<a href="{toggle_href}" target="_self" class="ai-theme-toggle" '
            f'title="{toggle_label}" aria-label="{toggle_label}">{toggle_icon}</a>'
            f'<a href="{login_href}" target="_self" class="ai-nav-link">Log In</a>'
            f'<a href="{demo_href}" target="_self" class="ai-btn ai-btn-demo ai-btn-sm">Try Demo</a>'
            f'<a href="{dashboard_href}" target="_self" class="ai-btn ai-btn-primary ai-btn-sm">'
            f"Go to Dashboard &rarr;</a>"
            f"</div>"
        )
        mobile_actions = (
            f'<a href="{login_href}" target="_self" class="ai-nav-link">Log In</a>'
            f'<a href="{signup_href}" target="_self" class="ai-nav-link">Create Account</a>'
            f'<a href="{demo_href}" target="_self" class="ai-btn ai-btn-demo">Try Demo</a>'
            f'<a href="{dashboard_href}" target="_self" class="ai-btn ai-btn-primary">'
            f"Go to Dashboard &rarr;</a>"
        )

    return f"""
    <header class="ai-nav">
        <div class="ai-container ai-nav-inner">
            {_brand_logo_html()}
            <nav class="ai-nav-right" aria-label="Primary navigation">
                <div class="ai-nav-links">
                    <a href="#home" class="ai-nav-link">Home</a>
                    <a href="#how-it-works" class="ai-nav-link">How It Works</a>
                    <a href="#features" class="ai-nav-link">Features</a>
                    <a href="#benefits" class="ai-nav-link">Benefits</a>
                </div>
                {desktop_actions}
            </nav>
            <div class="ai-mobile-controls">
                <a href="{toggle_href}" target="_self" class="ai-theme-toggle"
                   title="{toggle_label}" aria-label="{toggle_label}">{toggle_icon}</a>
                <details class="ai-mobile-nav">
                    <summary class="ai-mobile-toggle" aria-label="Open navigation menu">
                        {menu_icon}
                    </summary>
                    <div class="ai-mobile-drawer">
                        <a href="#home" class="ai-nav-link">Home</a>
                        <a href="#how-it-works" class="ai-nav-link">How It Works</a>
                        <a href="#features" class="ai-nav-link">Features</a>
                        <a href="#benefits" class="ai-nav-link">Benefits</a>
                        {mobile_actions}
                    </div>
                </details>
            </div>
        </div>
    </header>
    """


def _hero_mockup_html() -> str:
    return f"""
    <div class="ai-mockup-window" aria-label="Illustrative AI Interviewer session preview">
        <div class="ai-mockup-topbar">
            <div class="ai-mockup-title-group">
                <span class="ai-window-dots"><span></span><span></span><span></span></span>
                <span class="ai-mockup-session-label">Interview Session</span>
            </div>
            <div class="ai-mockup-meta-right">
                <span class="ai-preview-pill">Illustrative Preview</span>
                <span class="ai-timer-pill">{ICONS["clock"]} 05:00</span>
            </div>
        </div>
        <div class="ai-mockup-body">
            <div class="ai-mockup-profile-bar">
                <div class="ai-candidate-info">
                    <span class="ai-avatar-initials">AM</span>
                    <div>
                        <div class="ai-candidate-name">Candidate Profile</div>
                        <div class="ai-candidate-sub">Resume Verified &middot; Video &amp; Text Modes</div>
                    </div>
                </div>
                <span class="ai-role-badge">Software Developer</span>
            </div>

            <div class="ai-progress-row">
                <div class="ai-progress-labels">
                    <span>Interview Progress</span>
                    <span>Question 2 of 3</span>
                </div>
                <div class="ai-progress-track">
                    <div class="ai-progress-fill" style="width: 67%;"></div>
                </div>
            </div>

            <div class="ai-chat-preview">
                <div class="ai-chat-msg">
                    <span class="ai-chat-badge ai-chat-badge-ai">AI</span>
                    <p class="ai-chat-text">
                        Walk me through the REST API architecture you built in your capstone project and how you handled error states.
                    </p>
                </div>
                <div class="ai-chat-msg">
                    <span class="ai-chat-badge ai-chat-badge-user">You</span>
                    <p class="ai-chat-text">
                        I separated validation middleware from route handlers, added structured JSON errors, and reduced failed request debugging time...
                    </p>
                </div>
            </div>

            <div class="ai-mockup-score-footer">
                <div class="ai-mini-score-box">
                    <div class="ai-mini-score-caption">Sample Scorecard</div>
                    <div class="ai-mini-score-value">82<span>/100</span></div>
                </div>
                <div class="ai-mini-skills">
                    <span class="ai-mini-skill-chip">Communication <strong>85%</strong></span>
                    <span class="ai-mini-skill-chip">Relevance <strong>84%</strong></span>
                    <span class="ai-mini-skill-chip">Project Idea <strong>Included</strong></span>
                </div>
            </div>
        </div>
    </div>
    """


def _hero_section(
    dashboard_href: str = DASHBOARD_HREF,
    demo_href: str = DEMO_HREF,
) -> str:
    return f"""
    <section id="home" class="ai-hero">
        <div class="ai-container ai-hero-grid">
            <div>
                <div class="ai-eyebrow">
                    <span class="ai-eyebrow-dot"></span>
                    <span>AI-POWERED INTERVIEW PREPARATION</span>
                </div>
                <h1 class="ai-hero-title">
                    Your Next Interview.<br>
                    <span class="ai-text-accent">Your Best Performance.</span>
                </h1>
                <p class="ai-hero-desc">
                    Practice real-world job interviews with an AI interviewer, discover your skill gaps,
                    and get personalized feedback to become more confident and career-ready.
                </p>
                <div class="ai-hero-actions">
                    <a href="{dashboard_href}" target="_self" class="ai-btn ai-btn-primary ai-btn-lg">
                        Start Your Interview &rarr;
                    </a>
                    <a href="{demo_href}" target="_self" class="ai-btn ai-btn-demo ai-btn-lg">
                        Try Demo
                    </a>
                    <a href="#how-it-works" class="ai-btn ai-btn-secondary ai-btn-lg">
                        Explore How It Works
                    </a>
                </div>
                <div class="ai-hero-indicators">
                    <span class="ai-indicator">{ICONS["clock"]} 5-Minute AI Interviews</span>
                    <span class="ai-indicator">{ICONS["file_text"]} Resume-Based Questions</span>
                    <span class="ai-indicator">{ICONS["check_circle"]} Personalized Feedback</span>
                </div>
            </div>
            <div>
                {_hero_mockup_html()}
            </div>
        </div>
    </section>
    """


def _trust_strip_section() -> str:
    items = [
        (ICONS["cpu"], "AI-Powered Interviews"),
        (ICONS["file_text"], "Resume Analysis"),
        (ICONS["chart"], "Instant Performance Insights"),
        (ICONS["layers"], "Personalized Project Recommendations"),
    ]
    cards = "".join(
        f'<div class="ai-trust-item">'
        f'<span class="ai-trust-icon">{icon}</span>'
        f"<span>{label}</span>"
        f"</div>"
        for icon, label in items
    )
    return f"""
    <section class="ai-trust-strip" aria-label="Core capabilities">
        <div class="ai-container ai-trust-grid">
            {cards}
        </div>
    </section>
    """


def _problem_solution_section() -> str:
    return f"""
    <section class="ai-section">
        <div class="ai-container">
            <div class="ai-section-header">
                <h2 class="ai-section-title">
                    Interviews Are Easier When You Know Where You Stand.
                </h2>
                <p class="ai-section-subtitle">
                    Preparing for an interview is not just about reading questions. You need to understand
                    your strengths, identify what is missing, and know what to improve next.
                </p>
            </div>
            <div class="ai-problem-grid">
                <article class="ai-problem-card">
                    <div>
                        <div class="ai-problem-icon-row">
                            <span class="ai-icon-box">{ICONS["target"]}</span>
                            <span class="ai-problem-tag">Readiness Clarity</span>
                        </div>
                        <h3 class="ai-problem-title">Not Sure If You're Ready?</h3>
                        <p class="ai-problem-desc">
                            Students often prepare without knowing whether their knowledge and answers
                            meet actual job expectations.
                        </p>
                    </div>
                    <div class="ai-problem-visual">
                        <div class="ai-mini-meter-row">
                            <span>Role Expectation Alignment</span>
                            <span>Evaluated</span>
                        </div>
                        <div class="ai-progress-track">
                            <div class="ai-progress-fill" style="width: 78%;"></div>
                        </div>
                    </div>
                </article>

                <article class="ai-problem-card ai-problem-card-mid">
                    <div>
                        <div class="ai-problem-icon-row">
                            <span class="ai-icon-box">{ICONS["file_text"]}</span>
                            <span class="ai-problem-tag">Resume Analysis</span>
                        </div>
                        <h3 class="ai-problem-title">Missing Important Skills?</h3>
                        <p class="ai-problem-desc">
                            Your resume might look complete, but certain skills required for your
                            target role may still be missing.
                        </p>
                    </div>
                    <div class="ai-problem-visual">
                        <div class="ai-mini-tag-row">
                            <span class="ai-tag-neutral">Python</span>
                            <span class="ai-tag-neutral">REST APIs</span>
                            <span class="ai-tag-gap">+ SQL</span>
                            <span class="ai-tag-gap">+ System Design</span>
                        </div>
                    </div>
                </article>

                <article class="ai-problem-card ai-problem-card-dark-accent">
                    <div>
                        <div class="ai-problem-icon-row">
                            <span class="ai-icon-box">{ICONS["compass"]}</span>
                            <span class="ai-problem-tag">Actionable Direction</span>
                        </div>
                        <h3 class="ai-problem-title">Don't Know What to Build Next?</h3>
                        <p class="ai-problem-desc">
                            Without actionable guidance, it becomes difficult to decide which practical
                            skills or projects to focus on.
                        </p>
                    </div>
                    <div class="ai-problem-visual">
                        <div class="ai-mini-plan-line">
                            <span>{ICONS["check_circle_green"]}</span>
                            <span>1 tailored portfolio project to close skill gaps</span>
                        </div>
                    </div>
                </article>
            </div>
        </div>
    </section>
    """


def _how_it_works_section() -> str:
    return f"""
    <section id="how-it-works" class="ai-section ai-section-soft">
        <div class="ai-container">
            <div class="ai-section-header">
                <h2 class="ai-section-title">
                    From Resume to Interview-Ready in Four Simple Steps.
                </h2>
                <p class="ai-section-subtitle">
                    Everything you need to understand your interview readiness, in one simple experience.
                </p>
            </div>
            <div class="ai-steps-grid">
                <article class="ai-step-card">
                    <div>
                        <div class="ai-step-badge">
                            <span class="ai-step-num-dot">01</span>
                            <span>Step 01 &mdash; Enter Your Details</span>
                        </div>
                        <h3 class="ai-step-title">Tell Us About Yourself</h3>
                        <p class="ai-step-desc">
                            Enter your name and the job role you're targeting so the AI interviewer
                            can understand your career objective.
                        </p>
                    </div>
                    <div class="ai-step-preview">
                        <div class="ai-fake-field">
                            <div class="ai-fake-field-label">Candidate Name</div>
                            <div class="ai-fake-field-val">Alex Morgan</div>
                        </div>
                        <div class="ai-fake-field">
                            <div class="ai-fake-field-label">Target Job Role</div>
                            <div class="ai-fake-field-val">Software Developer</div>
                        </div>
                    </div>
                </article>

                <article class="ai-step-card">
                    <div>
                        <div class="ai-step-badge">
                            <span class="ai-step-num-dot">02</span>
                            <span>Step 02 &mdash; Upload Your Resume</span>
                        </div>
                        <h3 class="ai-step-title">Let AI Understand Your Profile</h3>
                        <p class="ai-step-desc">
                            Upload your resume so the platform can evaluate your background and identify
                            relevant skills for your selected role.
                        </p>
                    </div>
                    <div class="ai-step-preview">
                        <div class="ai-upload-dropzone">
                            <span style="color:#2563EB;">{ICONS["upload"]}</span>
                            <div class="ai-upload-filename">candidate_resume.pdf</div>
                            <div class="ai-upload-meta">PDF Parsed &middot; Questions Ready</div>
                        </div>
                    </div>
                </article>

                <article class="ai-step-card">
                    <div>
                        <div class="ai-step-badge">
                            <span class="ai-step-num-dot">03</span>
                            <span>Step 03 &mdash; Take Your AI Interview</span>
                        </div>
                        <h3 class="ai-step-title">Experience a Real Interview</h3>
                        <p class="ai-step-desc">
                            Complete a focused five-minute interview with an AI interviewer. Choose between
                            video-based and text-based interview modes.
                        </p>
                    </div>
                    <div class="ai-step-preview">
                        <div class="ai-mode-split">
                            <div class="ai-mode-mini">
                                <div class="ai-mode-mini-head">{ICONS["video"]} Video</div>
                                <div class="ai-mode-mini-sub">Interactive AI video interviewer</div>
                            </div>
                            <div class="ai-mode-mini">
                                <div class="ai-mode-mini-head">{ICONS["message"]} Text</div>
                                <div class="ai-mode-mini-sub">Structured written Q&amp;A mode</div>
                            </div>
                        </div>
                    </div>
                </article>

                <article class="ai-step-card">
                    <div>
                        <div class="ai-step-badge">
                            <span class="ai-step-num-dot">04</span>
                            <span>Step 04 &mdash; Receive Your Scorecard</span>
                        </div>
                        <h3 class="ai-step-title">Understand Your Performance</h3>
                        <p class="ai-step-desc">
                            Get a personalized evaluation of your answers, discover missing skills,
                            and receive a practical project recommendation to improve your profile.
                        </p>
                    </div>
                    <div class="ai-step-preview">
                        <div class="ai-mini-scorecard-list">
                            <div class="ai-mini-sc-row"><span>Overall Score</span><strong>82 / 100</strong></div>
                            <div class="ai-mini-sc-row"><span>Answer Feedback</span><span>Per Question</span></div>
                            <div class="ai-mini-sc-row"><span>Strengths &amp; Gaps</span><span>Highlighted</span></div>
                            <div class="ai-mini-sc-row"><span>Missing Skills + Project</span><span>Included</span></div>
                        </div>
                    </div>
                </article>
            </div>
        </div>
    </section>
    """


def _features_section() -> str:
    features = [
        (
            ICONS["cpu"],
            "Core Engine",
            "AI-Powered Interviewer",
            "Experience an interactive interview powered by AI that evaluates your responses and provides meaningful insights.",
            True,
        ),
        (
            ICONS["file_text"],
            "Tailored Context",
            "Resume-Based Preparation",
            "Upload your resume and let the platform assess your skills and professional background in relation to your target role.",
            False,
        ),
        (
            ICONS["video"],
            "Spoken Practice",
            "Video Interview Mode",
            "Practice through a video-based interview experience that helps you become more comfortable with interview interactions.",
            False,
        ),
        (
            ICONS["message"],
            "Flexible Format",
            "Text Interview Mode",
            "Prefer typing? Practice through an AI-powered text conversation and focus on structuring clear, relevant answers.",
            False,
        ),
        (
            ICONS["chart"],
            "Detailed Breakdown",
            "Personalized Scorecard",
            "Understand your performance with an overall score and detailed feedback on every individual answer.",
            True,
        ),
        (
            ICONS["layers"],
            "Career Roadmap",
            "Skill Gap and Project Recommendations",
            "Identify missing skills and receive one practical project recommendation to help strengthen your portfolio.",
            False,
        ),
    ]
    cards = []
    for icon, badge, title, desc, highlighted in features:
        cls = "ai-feature-card ai-feature-highlight" if highlighted else "ai-feature-card"
        cards.append(
            f'<article class="{cls}">'
            f'<div class="ai-feature-top">'
            f'<span class="ai-icon-box">{icon}</span>'
            f'<span class="ai-feature-badge">{badge}</span>'
            f"</div>"
            f'<h3 class="ai-feature-title">{title}</h3>'
            f'<p class="ai-feature-desc">{desc}</p>'
            f"</article>"
        )

    return f"""
    <section id="features" class="ai-section">
        <div class="ai-container">
            <div class="ai-section-header">
                <h2 class="ai-section-title">
                    Everything You Need to Improve Your Interview Readiness.
                </h2>
                <p class="ai-section-subtitle">
                    More than just interview practice. Get insights that help you understand
                    what to improve and how to move forward.
                </p>
            </div>
            <div class="ai-features-grid">
                {"".join(cards)}
            </div>
        </div>
    </section>
    """


def _scorecard_preview_section() -> str:
    metrics = [
        ("Communication", 85),
        ("Technical Knowledge", 78),
        ("Problem Solving", 82),
        ("Answer Relevance", 84),
    ]
    bars_html = "".join(
        f'<div>'
        f'<div class="ai-bar-item-head"><span>{label}</span><span>{val}%</span></div>'
        f'<div class="ai-progress-track"><div class="ai-progress-fill" style="width:{val}%;"></div></div>'
        f"</div>"
        for label, val in metrics
    )

    return f"""
    <section id="scorecard" class="ai-section ai-section-soft">
        <div class="ai-container">
            <div class="ai-section-header">
                <h2 class="ai-section-title">
                    Don't Just Practice. Know Exactly What to Improve.
                </h2>
                <p class="ai-section-subtitle">
                    Your interview ends with actionable insights, not just a score.
                </p>
            </div>

            <div class="ai-scorecard-layout">
                <div class="ai-scorecard-panel" aria-label="Illustrative sample scorecard preview">
                    <div class="ai-sc-header">
                        <div>
                            <div class="ai-sc-title">Personalized Interview Scorecard</div>
                            <div class="ai-sc-sub">Role: Software Developer &middot; Sample Output</div>
                        </div>
                        <span class="ai-preview-pill">Illustrative Sample</span>
                    </div>
                    <div class="ai-sc-body">
                        <div class="ai-sc-top-metrics">
                            <div class="ai-overall-score-card">
                                <div class="ai-overall-label">Overall Score</div>
                                <div class="ai-overall-number">82<span>/100</span></div>
                                <span class="ai-overall-status">Strong Foundation</span>
                            </div>
                            <div class="ai-bars-list">
                                {bars_html}
                            </div>
                        </div>

                        <div class="ai-eval-box">
                            <div class="ai-eval-label">Sample Answer Evaluation</div>
                            <div class="ai-eval-question">
                                "Tell me about a challenging project you worked on."
                            </div>
                            <p class="ai-eval-feedback">
                                Your response demonstrates a clear understanding of the situation.
                                However, adding measurable outcomes and explaining your individual
                                contribution would make the answer stronger.
                            </p>
                        </div>

                        <div class="ai-sc-bottom-grid">
                            <div class="ai-skills-box">
                                <div class="ai-sc-subhead">Skills to Strengthen</div>
                                <div class="ai-skill-tags">
                                    <span class="ai-skill-tag">SQL</span>
                                    <span class="ai-skill-tag">Problem Solving</span>
                                    <span class="ai-skill-tag">System Design</span>
                                </div>
                            </div>
                            <div class="ai-project-box">
                                <div class="ai-project-kicker">Your Next Recommended Project</div>
                                <div class="ai-project-name">Build a Job Application Tracker</div>
                                <p class="ai-project-desc">
                                    Develop a practical project to strengthen your technical knowledge
                                    and demonstrate your skills through a portfolio-ready application.
                                </p>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="ai-value-points">
                    <div class="ai-value-point">
                        <span class="ai-point-num">1</span>
                        <div>
                            <h3 class="ai-point-title">Understand your strengths.</h3>
                            <p class="ai-point-desc">
                                See which answers communicated clear thinking, relevant experience,
                                and strong alignment with your target job role.
                            </p>
                        </div>
                    </div>
                    <div class="ai-value-point">
                        <span class="ai-point-num">2</span>
                        <div>
                            <h3 class="ai-point-title">Discover what is holding you back.</h3>
                            <p class="ai-point-desc">
                                Spot missing details in individual answers and identify important
                                role skills that are missing or under-represented on your resume.
                            </p>
                        </div>
                    </div>
                    <div class="ai-value-point">
                        <span class="ai-point-num">3</span>
                        <div>
                            <h3 class="ai-point-title">Get a clear direction for your next learning step.</h3>
                            <p class="ai-point-desc">
                                Move forward with one concrete, practical project recommendation
                                designed to strengthen your resume before your next real interview.
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </section>
    """


def _benefits_section() -> str:
    benefits = [
        (
            ICONS["target"],
            "Personalized Experience",
            "Every interview is connected to the student's selected job role and uploaded resume.",
        ),
        (
            ICONS["clock"],
            "Focused Preparation",
            "A five-minute interview provides a structured way to practice and evaluate responses.",
        ),
        (
            ICONS["chart"],
            "Actionable Insights",
            "Understand individual answer performance instead of receiving only a generic interview score.",
        ),
        (
            ICONS["compass"],
            "Clear Next Steps",
            "Get a practical project recommendation to help improve your skills and portfolio.",
        ),
    ]
    cards = "".join(
        f'<article class="ai-benefit-card">'
        f'<span class="ai-icon-box">{icon}</span>'
        f"<div>"
        f'<h3 class="ai-benefit-title">{title}</h3>'
        f'<p class="ai-benefit-desc">{desc}</p>'
        f"</div>"
        f"</article>"
        for icon, title, desc in benefits
    )

    return f"""
    <section id="benefits" class="ai-section">
        <div class="ai-container">
            <div class="ai-section-header">
                <h2 class="ai-section-title">
                    A Smarter Way to Prepare for Your Career.
                </h2>
            </div>
            <div class="ai-benefits-grid">
                {cards}
            </div>
        </div>
    </section>
    """


def _final_cta_section(
    dashboard_href: str = DASHBOARD_HREF,
    demo_href: str = DEMO_HREF,
) -> str:
    return f"""
    <section class="ai-cta-section">
        <div class="ai-container">
            <div class="ai-cta-banner">
                <div class="ai-cta-content">
                    <h2 class="ai-cta-title">
                        Your Next Opportunity Starts With Better Preparation.
                    </h2>
                    <p class="ai-cta-desc">
                        Take your first AI-powered interview, discover where you stand, and build
                        a clearer path towards your career goals.
                    </p>
                    <div class="ai-cta-actions">
                        <a href="{dashboard_href}" target="_self" class="ai-btn ai-btn-white ai-btn-lg">
                            Go to Dashboard &rarr;
                        </a>
                        <a href="{demo_href}" target="_self" class="ai-btn ai-btn-white-outline ai-btn-lg">
                            Try Demo
                        </a>
                    </div>
                    <p class="ai-cta-sub">
                        Your next five minutes could change how you prepare for your next interview.
                    </p>
                </div>
            </div>
        </div>
    </section>
    """


def _footer_section(
    dashboard_href: str = DASHBOARD_HREF,
    login_href: str = LOGIN_HREF,
    demo_href: str = DEMO_HREF,
) -> str:
    return f"""
    <footer class="ai-footer">
        <div class="ai-container">
            <div class="ai-footer-top">
                <div>
                    {_brand_logo_html()}
                    <p class="ai-footer-brand-desc">
                        An AI-powered interview preparation platform designed to help students
                        evaluate their readiness, identify skill gaps, and take meaningful steps
                        towards their career goals.
                    </p>
                </div>
                <div class="ai-footer-cols">
                    <div>
                        <h3 class="ai-footer-heading">Quick Links</h3>
                        <ul class="ai-footer-list">
                            <li><a href="#home" class="ai-footer-link">Home</a></li>
                            <li><a href="#how-it-works" class="ai-footer-link">How It Works</a></li>
                            <li><a href="#features" class="ai-footer-link">Features</a></li>
                            <li><a href="{login_href}" target="_self" class="ai-footer-link">Log In</a></li>
                            <li><a href="{demo_href}" target="_self" class="ai-footer-link">Try Demo</a></li>
                            <li><a href="{dashboard_href}" target="_self" class="ai-footer-link">Go to Dashboard</a></li>
                        </ul>
                    </div>
                    <div>
                        <h3 class="ai-footer-heading">Product</h3>
                        <ul class="ai-footer-list">
                            <li><a href="#home" class="ai-footer-link">AI Interviewer</a></li>
                            <li><a href="#features" class="ai-footer-link">Resume Analysis</a></li>
                            <li><a href="#scorecard" class="ai-footer-link">Interview Feedback</a></li>
                        </ul>
                    </div>
                </div>
            </div>
            <div class="ai-footer-bottom">
                <span>&copy; 2026 AI Interviewer. All rights reserved.</span>
                <span>Built to make interview preparation smarter.</span>
            </div>
        </div>
    </footer>
    """


def build_landing_html(
    auth_user: dict | None = None,
    session_token: str | None = None,
    is_demo: bool = False,
    theme: str = "light",
) -> str:
    """Assemble the complete 10-section landing page HTML."""
    dashboard_href = _build_dashboard_href(session_token, is_demo, theme)
    login_href = _with_theme(LOGIN_HREF, theme)
    demo_href = _with_theme(DEMO_HREF, theme)
    sections = [
        _header_section(
            auth_user=auth_user,
            session_token=session_token,
            is_demo=is_demo,
            theme=theme,
        ),
        _hero_section(dashboard_href=dashboard_href, demo_href=demo_href),
        _trust_strip_section(),
        _problem_solution_section(),
        _how_it_works_section(),
        _features_section(),
        _scorecard_preview_section(),
        _benefits_section(),
        _final_cta_section(dashboard_href=dashboard_href, demo_href=demo_href),
        _footer_section(
            dashboard_href=dashboard_href,
            login_href=login_href,
            demo_href=demo_href,
        ),
    ]
    return f'<div class="ai-landing">{"".join(sections)}</div>'


def render_landing_page(
    auth_user: dict | None = None,
    session_token: str | None = None,
    is_demo: bool = False,
    theme: str = "light",
) -> None:
    """Inject landing page styles and render the complete landing page."""
    css = CSS_PATH.read_text(encoding="utf-8")
    if theme == "dark" and DARK_CSS_PATH.exists():
        css = f"{css}\n{DARK_CSS_PATH.read_text(encoding='utf-8')}"
    st.html(f"<style>{css}</style>")
    st.html(
        build_landing_html(
            auth_user=auth_user,
            session_token=session_token,
            is_demo=is_demo,
            theme=theme,
        )
    )


if __name__ == "__main__":
    import app

    app.run_router()
