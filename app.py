from io import BytesIO
import uuid
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image

APP_NAME = "Chat Nexy"

st.set_page_config(page_title=APP_NAME, page_icon="✦", layout="wide", initial_sidebar_state="collapsed")

st.markdown(
    """
    <style>
    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #212121 !important;
        color: #ececec !important;
        user-select: none !important;
        -webkit-user-select: none !important;
    }
    input, textarea {
        user-select: text !important;
        -webkit-user-select: text !important;
    }
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child {
        background-color: #171717 !important;
        border-right: 1px solid #2e2e2e !important;
    }
    .block-container {
        max-width: 820px !important;
        padding-top: 1rem !important;
        padding-bottom: 8.5rem !important;
    }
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
    .auth-card {
        background-color: #0d0d0d;
        border: 1px solid #2c2c2c;
        border-radius: 22px;
        padding: 28px 24px 18px 24px;
        max-width: 400px;
        margin: 8vh auto 12px auto;
        text-align: center;
        box-shadow: 0 18px 48px rgba(0, 0, 0, 0.8);
    }
    .copyright-note {
        text-align: center;
        color: #7a7a7a;
        font-size: 0.78rem;
        margin-top: 18px;
    }
    div[data-testid="stHorizontalBlock"]:last-of-type {
        position: fixed !important;
        bottom: 24px !important;
        left: 50% !important;
        transform: translateX(-50%) !important;
        width: min(780px, 95vw) !important;
        background-color: #2f2f2f !important;
        border: 1px solid #454545 !important;
        border-radius: 28px !important;
        padding: 6px 12px !important;
        z-index: 9999 !important;
        align-items: center !important;
    }
    div[data-testid="stHorizontalBlock"]:last-of-type input {
        background-color: transparent !important;
        border: none !important;
        color: #ececec !important;
    }
    .bottom-copyright {
        position: fixed;
        bottom: 3px;
        left: 0;
        width: 100%;
        text-align: center;
        color: #6e6e6e;
        font-size: 0.72rem;
        z-index: 9998;
    }
    #MainMenu, footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

api_key = st.secrets.get("GEMINI_API_KEY", "")

if "auth_done" not in st.session_state:
    saved_user = st.query_params.get("user", "")
    if saved_user:
        st.session_state.auth_done = True
        st.session_state.current_user = saved_user
    else:
        st.session_state.auth_done = False
        st.session_state.current_user = None

if "chats" not in st.session_state:
    cid = str(uuid.uuid4())[:8]
    st.session_state.chats = {cid: {"title": "New chat", "messages": []}}
    st.session_state.active_chat_id = cid

# Initial Sign-Up Screen (Clean, no GitHub symbol)
if not st.session_state.auth_done:
    st.markdown(
        f"""
        <div class="auth-card">
            <div style="font-size:2.2rem; margin-bottom:6px;">✦</div>
            <h2 style="margin:0 0 6px 0; color:#ffffff;">Welcome to {APP_NAME}</h2>
            <p style="color:#9e9e9e; font-size:0.9rem; margin:0;">
                Sign up with your Email or Username to get started
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    _, mid_col, _ = st.columns([1, 2, 1])
    with mid_col:
        user_id = st.text_input("Email or Username", placeholder="e.g. name@gmail.com")
        disp_name = st.text_input("Your Name (optional)", placeholder="Your Name")
        if st.button("✦ Sign up / Continue", type="primary", use_container_width=True):
            if user_id.strip():
                clean = user_id.strip().lstrip("@").split("@")[0]
                final_name = disp_name.strip() if disp_name.strip() else clean.title()
                st.session_state.current_user = final_name
                st.session_state.auth_done = True
                st.query_params["user"] = final_name
                st.rerun()
            else:
                st.warning("Please enter your email or username.")
        if st.button("Continue as Guest", use_container_width=True):
            st.session_state.current_user = None
            st.session_state.auth_done = True
            st.rerun()
        st.markdown(
            f"<div class='copyright-note'>© 2027 {APP_NAME} • Created by Mayank Beura. All rights reserved.</div>",
            unsafe_allow_html=True,
        )
    st.stop()
with st.sidebar:
    st.markdown(f"### ✦ {APP_NAME}")
    for cid in list(reversed(list(st.session_state.chats.keys()))):
        if st.button(f"💬 {st.session_state.chats[cid]['title']}", key=f"c_{cid}", use_container_width=True):
            st.session_state.active_chat_id = cid
            st.rerun()
    st.divider()
    st.caption(f"© 2027 {APP_NAME} • Mayank Beura")

# Top Bar: Star + Name | Pencil (New Chat) | Log Out / Sign Up
h1, h2, h3 = st.columns([6.5, 1, 2.5])
with h1:
    st.markdown(f"### ✦ {APP_NAME}")
with h2:
    if st.button("✏️", help="New Chat", use_container_width=True):
        nid = str(uuid.uuid4())[:8]
        st.session_state.chats[nid] = {"title": "New chat", "messages": []}
        st.session_state.active_chat_id = nid
        st.rerun()
with h3:
    label_txt = f"Log out ({st.session_state.current_user})" if st.session_state.current_user else "Sign up"
    if st.button(label_txt, use_container_width=True):
        st.session_state.current_user = None
        st.session_state.auth_done = False
        st.query_params.clear()
        st.rerun()

active_chat = st.session_state.chats[st.session_state.active_chat_id]
messages = active_chat["messages"]
user_name = st.session_state.current_user or "Guest"

if not messages:
    st.markdown(
        f"<div style='text-align:center; margin-top:14vh;'>"
        f"<div style='font-size:2.4rem;'>✦</div>"
        f"<p style='color:#10a37f;'>Hello, {user_name}</p>"
        f"<h2>What can I help with?</h2></div>",
        unsafe_allow_html=True,
    )

for idx, msg in enumerate(messages):
    with st.chat_message(msg["role"]):
        if msg.get("image"):
            st.image(msg["image"], width=280)
        if msg.get("content"):
            st.markdown(msg["content"])
        if msg.get("generated_img"):
            st.image(msg["generated_img"], use_container_width=True)
            st.download_button("⬇️ Download PNG", msg["generated_img"], f"chat_nexy_{idx}.png", "image/png", key=f"d_{idx}")

if not st.session_state.current_user and messages:
    st.info("💡 You're in Guest mode. Tap **Sign up** at the top-right anytime to save your name!")

c_pin, c_cam, c_mic, c_in, c_send = st.columns([0.8, 0.8, 0.8, 6.8, 0.8])
with c_pin:
    with st.popover("📎"):
        pin_file = st.file_uploader("Attach", type=["png", "jpg", "jpeg", "webp"], label_visibility="collapsed")
with c_cam:
    with st.popover("📷"):
        cam_file = st.camera_input("Camera", label_visibility="collapsed")
with c_mic:
    with st.popover("🎤"):
        mic_audio = st.audio_input("Mic", label_visibility="collapsed")
with c_in:
    text_prompt = st.text_input("Msg", placeholder=f"Message {APP_NAME}...", label_visibility="collapsed", key=f"in_{len(messages)}")
with c_send:
    st.button("↑", use_container_width=True)

st.markdown(
    f"<div class='bottom-copyright'>© 2027 {APP_NAME} • Created by Mayank Beura. All rights reserved.</div>",
    unsafe_allow_html=True,
)

img_file = pin_file or cam_file
if text_prompt.strip() or mic_audio:
    if not api_key:
        st.warning("Service temporarily unavailable.")
        st.stop()

    client = genai.Client(api_key=api_key)
    img_bytes = img_file.getvalue() if img_file else None

    if mic_audio and not text_prompt.strip():
        res = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=["Transcribe only the spoken words:", types.Part.from_bytes(data=mic_audio.getvalue(), mime_type="audio/wav")],
        )
        prompt = (res.text or "").strip()
    else:
        prompt = text_prompt.strip()

    if not messages:
        active_chat["title"] = prompt[:25]
    messages.append({"role": "user", "content": prompt, "image": img_bytes})

    lower = prompt.lower()
    is_pic = any(k in lower for k in ("image", "picture", "photo", "draw ", "paint ", "generate ", "create ")) or (
        img_bytes is not None and any(w in lower for w in ("add ", "put ", "remove ", "edit ", "change "))
    )

    if is_pic:
        with st.spinner("Creating picture..."):
            contents = [Image.open(BytesIO(img_bytes)), prompt] if img_bytes else [prompt]
            resp = client.models.generate_content(
                model="gemini-3.1-flash-image",
                contents=contents,
                config=types.GenerateContentConfig(response_modalities=["IMAGE"], image_config=types.ImageConfig(image_size="2K")),
            )
            for p in resp.candidates[0].content.parts:
                if p.inline_data:
                    buf = BytesIO()
                    Image.open(BytesIO(p.inline_data.data)).save(buf, format="PNG")
                    messages.append({"role": "assistant", "content": "", "generated_img": buf.getvalue()})
                    st.rerun()
    else:
        contents = [[m["content"]] for m in messages[-10:] if m.get("content")]
        reply = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=f"You are {APP_NAME}, created by Mayank Beura. Never say Google or OpenAI. User: {user_name}."
            ),
        )
        messages.append({"role": "assistant", "content": reply.text})
        st.rerun()
