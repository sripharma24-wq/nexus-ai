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

    /* ChatGPT-style Top Header Bar with Star Emblem */
    div[data-testid="stHorizontalBlock"]:first-of-type {
        border-bottom: 1px solid #2f2f2f !important;
        padding-bottom: 10px !important;
        margin-bottom: 8px !important;
        align-items: center !important;
    }
    .star-header {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 1.18rem;
        font-weight: 600;
        color: #ececec;
        letter-spacing: -0.2px;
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

    /* Top-right Log in / Sign up pill button */
    div[data-testid="stHorizontalBlock"]:first-of-type button {
        background-color: #ececec !important;
        color: #171717 !important;
        border: none !important;
        border-radius: 22px !important;
        padding: 6px 18px !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        float: right !important;
    }
    div[data-testid="stHorizontalBlock"]:first-of-type button:hover {
        background-color: #ffffff !important;
    }

    /* Pure-Black ChatGPT-Style Social Auth Modal */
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
    div[data-testid="stDialog"] button[kind="primary"]:hover {
        background-color: #e6e6e6 !important;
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
    div[data-testid="stHorizontalBlock"]:last-of-type [data-testid="stPopover"] > button:hover {
        background-color: #4a4a4a !important;
    }
    div[data-testid="stHorizontalBlock"]:last-of-type input {
        background-color: transparent !important;
        border: none !important;
        color: #ececec !important;
        box-shadow: none !important;
    }
    div[data-testid="stHorizontalBlock"]:last-of-type button[kind="secondary"] {
        background-color: #ececec !important;
        color: #171717 !important;
        border-radius: 50% !important;
        font-weight: 700 !important;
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

top_left, top_right = st.columns([7, 3])
with top_left:
    st.markdown(
        f"""
        <div class="star-header">
            <span class="star-badge">✦</span>
            <span>{APP_NAME}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with top_right:
    if st.session_state.current_user:
        if st.button(f"👤 {st.session_state.current_user} • Log out", key="top_logout"):
            st.session_state.current_user = None
            st.query_params.clear()
            st.rerun()
    else:
        if st.button("Log in / Sign up", key="top_login"):
            st.session_state.social_provider = None
            auth_modal()
active_chat = st.session_state.chats[st.session_state.active_chat_id]
messages = active_chat["messages"]
display_name = st.session_state.current_user if st.session_state.current_user else "Guest"

if len(messages) == 0:
    st.markdown(
        f"""
        <div style="text-align: center; margin-top: 14vh; margin-bottom: 3vh;">
            <div style="margin-bottom: 12px;">
                <span style="display:inline-flex; align-items:center; justify-content:center; width:46px; height:46px; border-radius:50%; background:#ffffff; color:#171717; font-size:1.6rem; font-weight:700;">
                    ✦
                </span>
            </div>
            <p style="color: #10a37f; font-weight: 500; font-size: 1.1rem; margin-bottom: 4px;">
                Hello, {display_name}
            </p>
            <h1 style="color: #ececec; font-weight: 600; font-size: 2rem; letter-spacing: -0.5px; margin-top: 0;">
                What can I help with?
            </h1>
        </div>
        """,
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
            st.download_button(
                label="⬇️ Download Full-Resolution PNG",
                data=msg["generated_img"],
                file_name=f"chat_nexy_{idx}.png",
                mime="image/png",
                key=f"dl_{st.session_state.active_chat_id}_{idx}",
            )

if not st.session_state.current_user and st.session_state.show_guest_reminder:
    st.markdown(
        f"""
        <div class="guest-reminder">
            💡 <b>You're chatting as a Guest.</b> Tap <b>Log in / Sign up</b> at the top-right corner to sign up with Google, GitHub, or Email!
        </div>
        """,
        unsafe_allow_html=True,
    )

def should_generate_picture(
    client: genai.Client, text: str, has_uploaded_image: bool
) -> bool:
    lower = text.lower().strip()
    fast_keywords = (
        "image",
        "picture",
        "photo",
        "wallpaper",
        "drawing",
        "painting",
        "illustration",
        "portrait",
        "logo",
        "icon",
        "poster",
        "draw ",
        "paint ",
        "render ",
        "sketch ",
    )
    if any(k in lower for k in fast_keywords):
        return True

    if has_uploaded_image:
        edit_words = (
            "add ",
            "put ",
            "place ",
            "insert ",
            "remove ",
            "delete ",
            "erase ",
            "edit ",
            "change ",
            "replace ",
            "turn ",
            "make it ",
            "make the ",
            "give ",
            "wear ",
        )
        if any(lower.startswith(w) or f" {w}" in lower for w in edit_words):
            return True

    try:
        check = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=(
                "Does the user want an image/picture generated or edited, or a visual scene created? "
                f"Reply ONLY YES or NO. User prompt: {text}"
            ),
        )
        return "YES" in (check.text or "").upper()
    except Exception:
        return False

def generate_or_edit_hd_image(
    client: genai.Client, prompt_text: str, ratio: str, ref_bytes=None
):
    contents = []
    if ref_bytes:
        contents.append(Image.open(BytesIO(ref_bytes)))
    contents.append(prompt_text)

    if not ref_bytes:
        img_cfg = types.ImageConfig(aspect_ratio=ratio, image_size="2K")
    else:
        img_cfg = types.ImageConfig(image_size="2K")

    response = client.models.generate_content(
        model="gemini-3.1-flash-image",
        contents=contents,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=img_cfg,
        ),
    )
    for part in response.candidates[0].content.parts:
        if part.inline_data:
            img = Image.open(BytesIO(part.inline_data.data))
            buf = BytesIO()
            img.save(buf, format="PNG")
            return buf.getvalue()
    raise RuntimeError("No image data returned by the model.")

col_pin, col_cam, col_mic, col_input, col_send = st.columns([0.8, 0.8, 0.8, 6.8, 0.8])

with col_pin:
    with st.popover("📎"):
        pin_file = st.file_uploader(
            "Attach photo",
            type=["png", "jpg", "jpeg", "webp"],
            label_visibility="collapsed",
        )
with col_cam:
    with st.popover("📷"):
        cam_file = st.camera_input("Take photo", label_visibility="collapsed")
with col_mic:
    with st.popover("🎤"):
        mic_audio = st.audio_input("Speak", label_visibility="collapsed")
with col_input:
    text_prompt = st.text_input(
        f"Message {APP_NAME}",
        placeholder=f"Message {APP_NAME}...",
        label_visibility="collapsed",
        key=f"msg_box_{len(messages)}",
    )
with col_send:
    send_clicked = st.button("↑", use_container_width=True)

active_image_file = pin_file or cam_file
submitted = bool(text_prompt.strip())

if submitted or mic_audio:
    if not api_key:
        st.warning(f"{APP_NAME} is currently offline for maintenance. Please try again shortly.")
        st.stop()

    client = genai.Client(api_key=api_key)
    img_bytes = active_image_file.getvalue() if active_image_file else None

    if mic_audio and not text_prompt.strip():
        with st.spinner("Listening..."):
            audio_bytes = mic_audio.getvalue()
            transcribe = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=[
                    "Transcribe this voice message accurately. Output only the spoken words.",
                    types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
                ],
            )
            prompt = (transcribe.text or "").strip()
            if not prompt:
                st.warning("Could not hear anything clearly. Try speaking again.")
                st.stop()
    else:
        prompt = text_prompt.strip()

    if len(messages) == 0:
        short_title = prompt[:28] + ("..." if len(prompt) > 28 else "")
        active_chat["title"] = short_title

    messages.append({"role": "user", "content": prompt, "image": img_bytes})

    if not st.session_state.current_user:
        st.session_state.show_guest_reminder = True

    with st.chat_message("user"):
        if img_bytes:
            st.image(img_bytes, width=280)
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            do_image = should_generate_picture(
                client, prompt, img_bytes is not None
            )

            if do_image:
                spinner_msg = (
                    "Editing your photo in high resolution..."
                    if img_bytes
                    else "Creating high-resolution picture..."
                )
                with st.spinner(spinner_msg):
                    hd_png = generate_or_edit_hd_image(
                        client, prompt, aspect_ratio, img_bytes
                    )
                st.image(hd_png, use_container_width=True)
                messages.append(
                    {
                        "role": "assistant",
                        "content": "",
                        "generated_img": hd_png,
                    }
                )
                st.rerun()
            else:
                contents = []
                for m in messages[-12:]:
                    if not m.get("content"):
                        continue
                    parts = [m["content"]]
                    if m.get("image"):
                        parts.append(
                            types.Part.from_bytes(
                                data=m["image"], mime_type="image/jpeg"
                            )
                        )
                    contents.append(parts)

                user_context = (
                    f" The user's name is {st.session_state.current_user}."
                    if st.session_state.current_user
                    else ""
                )

                def stream_reply():
                    for chunk in client.models.generate_content_stream(
                        model=model_choice,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            system_instruction=(
                                f"You are {APP_NAME}, a helpful, clear, and concise general AI assistant created and founded by Mayank Beura. "
                                "If anyone asks who created you, who made you, or who your founder is, always answer that you were created by Mayank Beura. "
                                "Never say you were created by Google or OpenAI. Never draw ASCII art."
                                + user_context
                            )
                        ),
                    ):
                        if chunk.text:
                            yield chunk.text

                reply = st.write_stream(stream_reply())
                messages.append({"role": "assistant", "content": reply})
                st.rerun()
        except Exception as e:
            st.error(f"Error: {e}")
