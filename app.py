from io import BytesIO
import uuid
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image

APP_NAME = "Chat Nexy"

st.set_page_config(
    page_title=APP_NAME,
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #212121 !important;
        color: #ececec !important;
    }
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child {
        background-color: #171717 !important;
        border-right: 1px solid #2e2e2e !important;
    }
    .block-container {
        max-width: 820px !important;
        padding-top: 1rem !important;
        padding-bottom: 7.5rem !important;
    }
    [data-testid="stSidebar"] button {
        background-color: transparent !important;
        color: #ececec !important;
        border: 1px solid #333333 !important;
        border-radius: 10px !important;
        text-align: left !important;
    }
    [data-testid="stSidebar"] button:hover {
        background-color: #2f2f2f !important;
    }

    /* Hide bot & user avatar icons just like ChatGPT */
    [data-testid="stChatMessageAvatarUser"],
    [data-testid="stChatMessageAvatarAssistant"] {
        display: none !important;
    }
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background-color: #2f2f2f !important;
        border-radius: 20px !important;
        padding: 12px 18px !important;
        margin-left: auto !important;
        max-width: 75% !important;
    }
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        background-color: transparent !important;
        padding: 8px 0px !important;
    }

    /* Star Header Emblem */
    .star-header {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 1.18rem;
        font-weight: 600;
        color: #ececec;
        letter-spacing: -0.2px;
        padding-top: 4px;
    }
    .star-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 30px;
        height: 30px;
        border-radius: 50%;
        background-color: #ffffff;
        color: #171717;
        font-size: 1.05rem;
        font-weight: 700;
    }

    /* Pure-Black ChatGPT-Style Auth Modal */
    div[data-testid="stDialog"] div[role="dialog"] {
        background-color: #0d0d0d !important;
        border: 1px solid #2c2c2c !important;
        border-radius: 22px !important;
        color: #ffffff !important;
        max-width: 410px !important;
        padding: 8px 6px !important;
        box-shadow: 0 18px 48px rgba(0, 0, 0, 0.85) !important;
    }
    div[data-testid="stDialog"] button[kind="secondary"] {
        background-color: #171717 !important;
        color: #ffffff !important;
        border: 1px solid #383838 !important;
        border-radius: 24px !important;
        font-weight: 500 !important;
        padding: 10px 16px !important;
        font-size: 0.95rem !important;
    }
    div[data-testid="stDialog"] button[kind="secondary"]:hover {
        background-color: #242424 !important;
        border-color: #555555 !important;
    }
    div[data-testid="stDialog"] input {
        background-color: #141414 !important;
        border: 1px solid #383838 !important;
        border-radius: 14px !important;
        color: #ffffff !important;
        padding: 11px 14px !important;
    }
    div[data-testid="stDialog"] button[kind="primary"] {
        background-color: #ffffff !important;
        color: #0d0d0d !important;
        border: none !important;
        border-radius: 24px !important;
        font-weight: 600 !important;
        padding: 11px 16px !important;
        font-size: 0.95rem !important;
    }

    /* Bottom Dock keeping Pin, Camera, Mic visibly right beside the chat input */
    div[data-testid="stHorizontalBlock"]:last-of-type {
        position: fixed !important;
        bottom: 14px !important;
        left: 50% !important;
        transform: translateX(-50%) !important;
        width: min(780px, 95vw) !important;
        background-color: #2f2f2f !important;
        border: 1px solid #454545 !important;
        border-radius: 28px !important;
        padding: 6px 12px !important;
        z-index: 9999 !important;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.45) !important;
        align-items: center !important;
    }
    div[data-testid="stHorizontalBlock"]:last-of-type [data-testid="stPopover"] > button {
        background-color: #3a3a3a !important;
        color: #ececec !important;
        border: 1px solid #525252 !important;
        border-radius: 50% !important;
        width: 38px !important;
        height: 38px !important;
        padding: 0 !important;
        font-size: 1.05rem !important;
    }
    div[data-testid="stHorizontalBlock"]:last-of-type input {
        background-color: transparent !important;
        border: none !important;
        color: #ececec !important;
        box-shadow: none !important;
    }

    .guest-reminder {
        background-color: #2a2a2a;
        border: 1px solid #3f3f3f;
        border-radius: 12px;
        padding: 10px 14px;
        margin-top: 8px;
        margin-bottom: 14px;
        font-size: 0.88rem;
        color: #d4d4d4;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)
api_key = st.secrets.get("GEMINI_API_KEY", "")

if "current_user" not in st.session_state:
    saved_name = st.query_params.get("user", "")
    st.session_state.current_user = saved_name if saved_name else None
if "chats" not in st.session_state:
    first_id = str(uuid.uuid4())[:8]
    st.session_state.chats = {first_id: {"title": "New chat", "messages": []}}
    st.session_state.active_chat_id = first_id
if "show_guest_reminder" not in st.session_state:
    st.session_state.show_guest_reminder = False
if "social_provider" not in st.session_state:
    st.session_state.social_provider = None

def create_new_chat():
    new_id = str(uuid.uuid4())[:8]
    st.session_state.chats[new_id] = {"title": "New chat", "messages": []}
    st.session_state.active_chat_id = new_id
    st.session_state.show_guest_reminder = False

def complete_login(handle_or_email: str, name_str: str = ""):
    clean = handle_or_email.strip().lstrip("@")
    display = name_str.strip() if name_str.strip() else clean.split("@")[0].title()
    st.session_state.current_user = display
    st.query_params["user"] = display
    st.session_state.show_guest_reminder = False
    st.session_state.social_provider = None
    st.rerun()

@st.dialog("Log in or sign up")
def auth_modal():
    st.markdown(
        "<p style='text-align:center; color:#9e9e9e; font-size:0.9rem; margin-top:-6px; margin-bottom:16px;'>"
        "Continue with a social account or email to personalize Chat Nexy."
        "</p>",
        unsafe_allow_html=True,
    )

    if st.button("🇬  Continue with Google", type="secondary", use_container_width=True):
        st.session_state.social_provider = "Google"
    if st.button("🐙  Continue with GitHub", type="secondary", use_container_width=True):
        st.session_state.social_provider = "GitHub"

    if st.session_state.social_provider:
        prov = st.session_state.social_provider
        placeholder_txt = "name@gmail.com" if prov == "Google" else "github-username or email"
        s_id = st.text_input(f"{prov} Account", placeholder=placeholder_txt, key="s_id")
        s_name = st.text_input("Display Name (optional)", placeholder="Your Name", key="s_name")
        if st.button(f"Continue with {prov}", type="primary", use_container_width=True, key="s_confirm"):
            if s_id.strip():
                complete_login(s_id, s_name)
            else:
                st.warning(f"Enter your {prov} email or username.")

    st.markdown(
        """
        <div style="display:flex; align-items:center; text-align:center; margin: 14px 0;">
            <div style="flex:1; border-bottom:1px solid #2e2e2e;"></div>
            <span style="padding:0 12px; color:#7a7a7a; font-size:0.78rem; font-weight:600;">OR</span>
            <div style="flex:1; border-bottom:1px solid #2e2e2e;"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    email_val = st.text_input("Email address", placeholder="Email address", label_visibility="collapsed")
    name_val = st.text_input("Your name", placeholder="Your name (optional)", label_visibility="collapsed")

    if st.button("Continue", type="primary", use_container_width=True, key="email_continue"):
        if email_val.strip():
            complete_login(email_val, name_val)
        else:
            st.warning("Please enter your email address.")
with st.sidebar:
    st.markdown(f"### ✦ {APP_NAME}")
    if st.button("＋  New chat", use_container_width=True):
        create_new_chat()
        st.rerun()

    st.markdown("#### Your chats")
    for cid in list(reversed(list(st.session_state.chats.keys()))):
        chat_title = st.session_state.chats[cid]["title"]
        prefix = "💬 " if cid == st.session_state.active_chat_id else "📄 "
        if st.button(f"{prefix}{chat_title}", key=f"chat_{cid}", use_container_width=True):
            st.session_state.active_chat_id = cid
            st.rerun()

    st.divider()
    with st.expander("💌 Invite Friends", expanded=False):
        st.caption("Share Chat Nexy with friends:")
        st.code("https://streamlit.app", language=None)

    with st.expander("⚙️ Settings", expanded=False):
        model_choice = st.selectbox(
            "Text Model",
            [
                "gemini-3.5-flash-lite",
                "gemini-3.8-flash",
                "gemini-3.1-pro-preview",
            ],
            index=0,
        )
        aspect_ratio = st.selectbox(
            "Picture Shape",
            ["1:1", "16:9", "9:16", "4:3", "3:4"],
            index=0,
        )

header_col1, header_col2 = st.columns([6, 4])
with header_col1:
    st.markdown(
        f"""
        <div class="star-header">
            <span class="star-badge">✦</span>
            <span>{APP_NAME}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with header_col2:
    if st.session_state.current_user:
        if st.button(f"👤 {st.session_state.current_user} • Log out", key="top_logout", use_container_width=True):
            st.session_state.current_user = None
            st.query_params.clear()
            st.rerun()
    else:
        if st.button("Log in / Sign up", key="top_login", type="primary", use_container_width=True):
            st.session_state.social_provider = None
            auth_modal()

st.divider()
