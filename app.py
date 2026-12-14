import streamlit as st
import streamlit.components.v1 as components
from ai_helpers import make_questions, score_interview
from auth import delete_session, get_demo_user, get_user_by_session
from auth_ui import render_auth_page
from avatar import create_interviewer, get_conversation_text, get_minutes_left
from dashboard_ui import (
    inject_dashboard_styles,
    render_chat_messages,
    render_dashboard_theme_toggle,
    render_dashboard_topbar,
    render_mac_header,
)
from landing import render_landing_page
from roles import format_allowed_roles, resolve_role
from utils import ERRORS, clean_one_line, is_missing_key_error, read_resume

KNOWN_FRIENDLY_ERRORS = set(ERRORS.values())


# Return a safe friendly message for any exception so no traceback is ever shown.
def friendly_error(err):
    message = str(err)
    if message in KNOWN_FRIENDLY_ERRORS or is_missing_key_error(err):
        return message
    return ERRORS["UNEXPECTED"]


# Set up default session memory keys and check free avatar minutes once per session.
def init_session():
    defaults = {
        "step": "name",
        "chat": [{"who": "assistant", "text": "Hi! I'm MAC, your AI interviewer. What's your name?"}],
        "typing_pending": 1,
        "name": "",
        "role": "",
        "resume_text": "",
        "questions": [],
        "mode": "",
        "agent_id": "",
        "answers": [],
        "conversation_text": "",
        "result": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    if "minutes_left" not in st.session_state:
        notice = st.empty()
        notice.caption("Checking free avatar minutes...")
        st.session_state["minutes_left"] = get_minutes_left()
        notice.empty()


# Show MAC's header card, step progress, and free avatar minutes status.
def show_header():
    render_mac_header(st.session_state["step"], st.session_state["minutes_left"])


# Draw all saved chat bubbles in order with MAC's avatar and typing effect.
def show_chat_history():
    render_chat_messages(st.session_state["chat"], st.session_state.get("name", ""))


# Screen 1: welcome message and name input.
def show_name_screen():
    show_header()
    show_chat_history()
    user_input = st.chat_input("Type your name and press Enter")
    if user_input is None:
        return

    name = clean_one_line(user_input, 40)
    if not name:
        st.error(ERRORS["E1"])
        return

    st.session_state["name"] = name
    st.session_state["chat"].append({"who": "user", "text": name})
    st.session_state["chat"].append(
        {
            "who": "assistant",
            "text": (
                f"Nice to meet you, {name}! Which role are you applying for? "
                f"Available roles: {format_allowed_roles()}."
            ),
        }
    )
    st.session_state["typing_pending"] = 1
    st.session_state["step"] = "role"
    st.rerun()


# Screen 2: ask which role the candidate is applying for.
def show_role_screen():
    show_header()
    show_chat_history()
    allowed_list = format_allowed_roles()
    st.caption(f"Available roles: {allowed_list}")
    user_input = st.chat_input("Type one of the available roles (e.g., Data Scientist, ML Engineer)")
    if user_input is None:
        return

    raw_role = clean_one_line(user_input, 60)
    if not raw_role:
        st.error(ERRORS["E2"])
        return

    role = resolve_role(raw_role)
    if not role:
        st.warning(
            f"Sorry, please choose one of the given roles: {allowed_list}.",
            icon=":material/warning:",
        )
        return

    st.session_state["role"] = role
    st.session_state["chat"].append({"who": "user", "text": role})
    st.session_state["chat"].append(
        {"who": "assistant", "text": "Great. Please upload your resume as a PDF."}
    )
    st.session_state["typing_pending"] = 1
    st.session_state["step"] = "resume"
    st.rerun()


# Generate the 3 interview questions from the saved role and resume text.
def _run_question_step():
    try:
        with st.spinner("Writing your interview questions..."):
            questions = make_questions(
                st.session_state["role"], st.session_state["resume_text"]
            )
    except Exception as err:
        st.session_state["question_error"] = friendly_error(err)
        st.rerun()

    st.session_state["questions"] = questions
    name = st.session_state["name"]
    st.session_state["chat"].append(
        {"who": "assistant", "text": f"Your 3 questions are ready, {name}."}
    )
    st.session_state["chat"].append(
        {"who": "assistant", "text": "How would you like to take the interview?"}
    )
    st.session_state["typing_pending"] = 2
    st.session_state["step"] = "choose"
    st.rerun()


# Screen 3: upload the PDF resume and generate the 3 tailored questions.
def show_resume_screen():
    show_header()
    show_chat_history()
    uploaded_file = st.file_uploader(
        "Upload your resume (PDF only, up to 5 MB)", type=["pdf"]
    )
    continue_clicked = st.button(
        "Continue",
        type="primary",
        icon=":material/arrow_forward:",
        disabled=(uploaded_file is None),
    )
    st.caption(
        "Your resume text is sent to an AI service to write your questions. This app does not store it anywhere."
    )

    if continue_clicked:
        st.session_state.pop("question_error", None)
        try:
            with st.spinner("Reading your resume..."):
                st.session_state["resume_text"] = read_resume(uploaded_file)
        except Exception as err:
            st.session_state["resume_text"] = ""
            st.error(friendly_error(err))
            return
        _run_question_step()

    question_error = st.session_state.get("question_error")
    if question_error:
        st.error(question_error)
        if question_error != ERRORS["E16"] and st.button("Try again", icon=":material/refresh:"):
            st.session_state.pop("question_error", None)
            _run_question_step()


# Screen 4: let the user choose between video interview and text mode.
def show_choose_screen():
    show_header()
    show_chat_history()

    minutes = st.session_state["minutes_left"]
    video_disabled = minutes is not None and minutes < 2
    col1, col2 = st.columns(2)
    with col1:
        start_video = st.button(
            "Start video interview",
            type="primary",
            icon=":material/videocam:",
            disabled=video_disabled,
            width="stretch",
        )
        st.caption(
            "Uses up to 2 free avatar minutes. Allow your microphone when the browser asks."
        )
        if video_disabled:
            st.warning(ERRORS["E9"], icon=":material/warning:")
    with col2:
        use_text = st.button(
            "Use text mode",
            icon=":material/chat:",
            width="stretch",
        )
        st.caption("Same 3 questions, but you type your answers.")

    if start_video:
        _start_video_interview()
    elif use_text:
        st.session_state["mode"] = "text"
        st.session_state["step"] = "text"
        st.rerun()


# Create the Beyond Presence avatar interviewer and move to the video screen.
def _start_video_interview():
    try:
        with st.spinner("Getting your video interviewer ready..."):
            agent_id = create_interviewer(
                st.session_state["name"],
                st.session_state["role"],
                st.session_state["questions"],
            )
    except Exception as err:
        message = friendly_error(err)
        if message == ERRORS["E9"]:
            st.session_state["minutes_left"] = 0
            st.rerun()
        st.error(message)
        return

    st.session_state["agent_id"] = agent_id
    st.session_state["mode"] = "video"
    st.session_state["step"] = "video"
    st.rerun()


# Screen 5a: embed the live Beyond Presence video interviewer.
def show_video_screen():
    show_header()
    st.header(f"Your interview, {st.session_state['name']}")
    st.write(
        "Allow your microphone when your browser asks. The interviewer will greet you and ask 3 short questions, one at a time. Speak your answer, then wait for the next question. The interview lasts about 90 seconds and ends by itself after at most 2 minutes."
    )
    agent_id = st.session_state["agent_id"]
    embed_html = (
        f'<iframe src="https://bey.chat/{agent_id}" '
        'allow="camera; microphone; fullscreen" allowfullscreen '
        'style="width:100%; height:600px; border:1px solid #E2E8F0; border-radius:12px;"></iframe>'
    )
    components.html(embed_html, height=620)
    st.link_button(
        "Video not showing? Open it in a new tab",
        f"https://bey.chat/{agent_id}",
        icon=":material/open_in_new:",
    )

    if st.button(
        "I finished the interview",
        type="primary",
        icon=":material/check_circle:",
        width="stretch",
    ):
        st.session_state["conversation_text"] = ""
        st.session_state.pop("scoring_error", None)
        st.session_state.pop("scoring_error_type", None)
        st.session_state["step"] = "scoring"
        st.rerun()


# Screen 5b: text-mode interview with 3 answer boxes.
def show_text_screen():
    show_header()
    st.header(f"Text interview for {st.session_state['role']}")
    st.write("Answer each question in a few sentences.")

    for i, question in enumerate(st.session_state["questions"], start=1):
        st.markdown(f"**Question {i} of 3: {question}**")
        st.text_area(
            f"Question {i}",
            key=f"text_answer_{i}",
            height=150,
            label_visibility="collapsed",
            placeholder="Type your answer here",
        )

    if st.button(
        "Submit my answers",
        type="primary",
        icon=":material/send:",
        width="stretch",
    ):
        answers = [
            st.session_state.get(f"text_answer_{i}", "").strip() for i in range(1, 4)
        ]
        if all(not ans for ans in answers):
            st.error(ERRORS["E14"])
            return
        st.session_state["answers"] = answers
        st.session_state["mode"] = "text"
        st.session_state["conversation_text"] = ""
        st.session_state.pop("scoring_error", None)
        st.session_state.pop("scoring_error_type", None)
        st.session_state["step"] = "scoring"
        st.rerun()


# Show recovery buttons when transcript fetching or scoring fails on Screen 6.
def _show_scoring_error_buttons():
    err_type = st.session_state.get("scoring_error_type")
    if err_type == "scoring":
        if st.button("Try again", type="primary", icon=":material/refresh:"):
            st.session_state.pop("scoring_error", None)
            st.session_state.pop("scoring_error_type", None)
            st.rerun()
        return

    col1, col2 = st.columns(2)
    retry_label = (
        "Try the video interview again"
        if err_type == "transcript_e13"
        else "Try again"
    )
    with col1:
        if st.button(
            retry_label,
            type="primary",
            icon=":material/refresh:",
            width="stretch",
        ):
            st.session_state.pop("scoring_error", None)
            st.session_state.pop("scoring_error_type", None)
            if err_type == "transcript_e13":
                st.session_state["step"] = "choose"
            st.rerun()
    with col2:
        if st.button("Use text mode", icon=":material/chat:", width="stretch"):
            st.session_state.pop("scoring_error", None)
            st.session_state.pop("scoring_error_type", None)
            st.session_state["conversation_text"] = ""
            st.session_state["mode"] = "text"
            st.session_state["step"] = "text"
            st.rerun()


# Collect the video transcript or format typed answers before scoring.
def _prepare_conversation_text():
    if st.session_state["mode"] == "text":
        pairs = zip(st.session_state["questions"], st.session_state["answers"])
        st.session_state["conversation_text"] = "\n\n".join(
            f"Question {i}: {q}\nAnswer {i}: {a}"
            for i, (q, a) in enumerate(pairs, start=1)
        )
        return

    if st.session_state["conversation_text"]:
        return

    try:
        with st.spinner("Collecting what was said in your interview..."):
            st.session_state["conversation_text"] = get_conversation_text(
                st.session_state["agent_id"]
            )
    except Exception as err:
        message = friendly_error(err)
        st.session_state["scoring_error"] = message
        st.session_state["scoring_error_type"] = (
            "transcript_e13" if message == ERRORS["E13"] else "transcript"
        )
        st.rerun()


# Screen 6: fetch the video transcript if needed, then score the interview.
def show_scoring_screen():
    if st.session_state.get("scoring_error"):
        st.error(st.session_state["scoring_error"])
        _show_scoring_error_buttons()
        return

    _prepare_conversation_text()

    try:
        with st.spinner("Scoring your answers..."):
            st.session_state["result"] = score_interview(
                st.session_state["role"],
                st.session_state["resume_text"],
                st.session_state["questions"],
                st.session_state["conversation_text"],
            )
    except Exception as err:
        st.session_state["scoring_error"] = friendly_error(err)
        st.session_state["scoring_error_type"] = "scoring"
        st.rerun()

    st.session_state["step"] = "scorecard"
    st.rerun()


# Screen 7: show the final scorecard, missing skills, and project idea.
def show_scorecard_screen():
    show_header()
    result = st.session_state["result"]
    st.header("Your interview scorecard")
    st.caption(f"{st.session_state['name']} · {st.session_state['role']}")

    col1, col2 = st.columns(2)
    col1.metric("Interview score", f"{result['interview_score']} / 100")
    col2.metric("Resume fit for this role", f"{result['resume_fit_percent']}%")

    st.subheader("How you did, question by question")
    for i, ans in enumerate(result["answers"], start=1):
        with st.expander(f"Q{i}: {ans['question']}  ·  {ans['score']}/10"):
            st.markdown(f"**What you said:** {ans['summary']}")
            st.markdown("**What was missing:**")
            if ans["missing"]:
                for point in ans["missing"]:
                    st.markdown(f"- {point}")
            else:
                st.write("Nothing important was missing.")

    st.subheader("Skills missing from your resume")
    for skill in result["missing_skills"]:
        st.markdown(f"- {skill}")

    st.subheader("One project to add to your resume")
    with st.container(border=True):
        st.write(result["project_idea"])

    if st.button(
        "Start a new interview",
        type="primary",
        icon=":material/restart_alt:",
        width="stretch",
    ):
        st.session_state.clear()
        st.rerun()


# Render the top navigation bar and active interview screen without a left sidebar.
def main():
    active_theme = "dark" if st.query_params.get("theme") == "dark" else "light"
    inject_dashboard_styles(theme=active_theme)
    init_session()
    step = st.session_state["step"]
    render_dashboard_topbar(
        auth_user=st.session_state.get("auth_user"),
        session_token=st.query_params.get("session"),
        is_demo=st.query_params.get("demo") == "1",
        step=step,
        theme=active_theme,
    )

    screens = {
        "name": show_name_screen,
        "role": show_role_screen,
        "resume": show_resume_screen,
        "choose": show_choose_screen,
        "video": show_video_screen,
        "text": show_text_screen,
        "scoring": show_scoring_screen,
        "scorecard": show_scorecard_screen,
    }
    screen_fn = screens.get(step, show_name_screen)
    with st.container(key="dash_body"):
        render_dashboard_theme_toggle(theme=active_theme)
        try:
            screen_fn()
        except Exception as err:
            # Let Streamlit's internal rerun/stop signals pass through without showing an error.
            if type(err).__name__ in ("RerunException", "StopException"):
                raise
            st.error(ERRORS["UNEXPECTED"])


# Resolve the authenticated user from ?demo=1 or ?session=<token>, surviving session_state resets.
def _resolve_authenticated_user():
    if st.query_params.get("demo") == "1":
        user = get_demo_user()
        st.session_state["auth_user"] = user
        return user

    token = st.query_params.get("session")
    if token:
        user = get_user_by_session(token)
        if user:
            st.session_state["auth_user"] = user
            return user
        del st.query_params["session"]

    st.session_state.pop("auth_user", None)
    return None


# Route between landing page, login/signup, 1-click demo, logout, and the gated interview app.
def run_router():
    active_view = st.query_params.get("view", "landing")
    active_theme = "dark" if st.query_params.get("theme") == "dark" else "light"

    if active_view == "logout":
        delete_session(st.query_params.get("session"))
        st.query_params.clear()
        if active_theme == "dark":
            st.query_params["theme"] = "dark"
        st.session_state.clear()
        active_view = "landing"

    if active_view == "demo":
        if "session" in st.query_params:
            del st.query_params["session"]
        st.query_params["demo"] = "1"
        st.query_params["view"] = "interview"
        st.session_state["auth_user"] = get_demo_user()
        active_view = "interview"

    if st.query_params.get("reset") == "1":
        del st.query_params["reset"]
        st.session_state.clear()

    auth_user = _resolve_authenticated_user()
    session_token = st.query_params.get("session")
    is_demo = st.query_params.get("demo") == "1"

    if active_view == "interview":
        if auth_user is not None:
            st.set_page_config(
                page_title="AI Interviewer — Dashboard",
                layout="wide",
                initial_sidebar_state="collapsed",
            )
            main()
        else:
            st.set_page_config(
                page_title="Sign In — AI Interviewer",
                layout="wide",
                initial_sidebar_state="collapsed",
            )
            render_auth_page(
                mode="login",
                notice="Please sign in, create an account, or click Try Demo to enter the interview dashboard.",
                theme=active_theme,
            )
        return

    if active_view in ("login", "signup"):
        title = "Create Account — AI Interviewer" if active_view == "signup" else "Sign In — AI Interviewer"
        st.set_page_config(
            page_title=title,
            layout="wide",
            initial_sidebar_state="collapsed",
        )
        render_auth_page(
            mode=active_view,
            auth_user=auth_user,
            session_token=session_token,
            is_demo=is_demo,
            theme=active_theme,
        )
        return

    st.set_page_config(
        page_title="AI Interviewer — AI-Powered Interview Preparation",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    render_landing_page(
        auth_user=auth_user,
        session_token=session_token,
        is_demo=is_demo,
        theme=active_theme,
    )


if __name__ == "__main__":
    run_router()
