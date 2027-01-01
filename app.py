from io import BytesIO
import uuid
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image

st.set_page_config(
    page_title="Nexus AI",
    page_icon="💠",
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
        max-width: 780px !important;
        padding-top: 2rem !important;
        padding-bottom: 6rem !important;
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
    [data-testid="stBottom"], [data-testid="stBottom"] > div {
        background-color: #212121 !important;
    }
    [data-testid="stChatInput"] {
        background-color: #2f2f2f !important;
        border: 1px solid #424242 !important;
        border-radius: 26px !important;
        max-width: 780px !important;
        margin: 0 auto !important;
    }
    [data-testid="stChatInput"] textarea {
        color: #ececec !important;
    }
    [data-testid="stPopover"] > button {
        background-color: #2f2f2f !important;
        color: #ececec !important;
        border: 1px solid #424242 !important;
        border-radius: 20px !important;
        padding: 4px 12px !important;
    }
    [data-testid="stPopover"] > button:hover {
        background-color: #3a3a3a !important;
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

# Load API key silently from Streamlit Secrets (never shown to users)
api_key = st.secrets.get("GEMINI_API_KEY", "")

if "users_db" not in st.session_state:
    st.session_state.users_db = {}
if "current_user" not in st.session_state:
    saved_name = st.query_params.get("user", "")
    st.session_state.current_user = saved_name if saved_name else None
if "chats" not in st.session_state:
    first_id = str(uuid.uuid4())[:8]
    st.session_state.chats = {first_id: {"title": "New chat", "messages": []}}
    st.session_state.active_chat_id = first_id
if "show_guest_reminder" not in st.session_state:
    st.session_state.show_guest_reminder = False

def create_new_chat():
    new_id = str(uuid.uuid4())[:8]
    st.session_state.chats[new_id] = {"title": "New chat", "messages": []}
    st.session_state.active_chat_id = new_id
    st.session_state.show_guest_reminder = False

with st.sidebar:
    st.markdown("### 💠 Nexus AI")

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

    if st.session_state.current_user:
        st.markdown(f"👤 **{st.session_state.current_user}**")
        if st.button("Log out (Switch to Guest)", use_container_width=True):
            st.session_state.current_user = None
            st.query_params.clear()
            st.rerun()
    else:
        st.markdown("👤 **Guest Mode**")
        with st.expander("Sign up / Log in", expanded=False):
            tab_signup, tab_login = st.tabs(["Sign up", "Log in"])
            with tab_signup:
                su_name = st.text_input("Your Name", key="su_name")
                su_email = st.text_input("Email", key="su_email")
                su_pass = st.text_input("Password", type="password", key="su_pass")
                if st.button("Create Account", use_container_width=True):
                    if su_name.strip() and su_email.strip():
                        st.session_state.users_db[su_email.strip().lower()] = {
                            "name": su_name.strip(),
                            "password": su_pass,
                        }
                        st.session_state.current_user = su_name.strip()
                        st.query_params["user"] = su_name.strip()
                        st.session_state.show_guest_reminder = False
                        st.rerun()
                    else:
                        st.warning("Enter your name and email.")
            with tab_login:
                li_email = st.text_input("Email", key="li_email")
                li_pass = st.text_input("Password", type="password", key="li_pass")
                if st.button("Log in", use_container_width=True):
                    rec = st.session_state.users_db.get(li_email.strip().lower())
                    if rec and rec["password"] == li_pass:
                        st.session_state.current_user = rec["name"]
                        st.query_params["user"] = rec["name"]
                        st.session_state.show_guest_reminder = False
                        st.rerun()
                    else:
                        st.error("Account not found. Please Sign up first.")

    st.divider()
    with st.expander("⚙️ Settings", expanded=False):
        model_choice = st.selectbox(
            "Model",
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
active_chat = st.session_state.chats[st.session_state.active_chat_id]
messages = active_chat["messages"]
display_name = st.session_state.current_user if st.session_state.current_user else "Guest"

if len(messages) == 0:
    st.markdown(
        f"""
        <div style="text-align: center; margin-top: 18vh; margin-bottom: 3vh;">
            <p style="color: #10a37f; font-weight: 500; font-size: 1.15rem; margin-bottom: 6px;">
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
                file_name=f"nexus_ai_{idx}.png",
                mime="image/png",
                key=f"dl_{st.session_state.active_chat_id}_{idx}",
            )

if not st.session_state.current_user and st.session_state.show_guest_reminder:
    st.markdown(
        """
        <div class="guest-reminder">
            💡 <b>You're chatting as a Guest.</b> Open the left sidebar and <b>Sign up</b> for free to personalize Nexus AI with your name and keep your chats organized!
        </div>
        """,
        unsafe_allow_html=True,
    )

c_pin, c_cam, c_mic, _ = st.columns([1, 1, 1, 7])
with c_pin:
    with st.popover("📎"):
        pin_file = st.file_uploader(
            "Attach photo",
            type=["png", "jpg", "jpeg", "webp"],
            label_visibility="collapsed",
        )
with c_cam:
    with st.popover("📷"):
        cam_file = st.camera_input("Take photo", label_visibility="collapsed")
with c_mic:
    with st.popover("🎤"):
        mic_audio = st.audio_input("Speak", label_visibility="collapsed")

active_image_file = pin_file or cam_file

def wants_picture_output(text: str, has_uploaded_image: bool) -> bool:
    lower = text.lower().strip()
    create_triggers = (
        "generate an image",
        "generate image",
        "create an image",
        "create a picture",
        "generate a picture",
        "draw ",
        "make an image",
        "make a picture",
        "paint ",
        "render ",
    )
    if any(lower.startswith(t) or f" {t}" in lower for t in create_triggers):
        return True

    if has_uploaded_image:
        edit_triggers = (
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
            "give him ",
            "give her ",
            "give it ",
            "wear ",
        )
        if any(lower.startswith(t) or f" {t}" in lower for t in edit_triggers):
            return True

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

text_prompt = st.chat_input("Message Nexus AI")

if text_prompt or mic_audio:
    if not api_key:
        st.warning("Nexus AI is currently offline for maintenance. Please try again shortly.")
        st.stop()

    client = genai.Client(api_key=api_key)
    img_bytes = active_image_file.getvalue() if active_image_file else None

    if mic_audio and not text_prompt:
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
        prompt = text_prompt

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
            do_image = wants_picture_output(prompt, img_bytes is not None)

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
                                "You are Nexus AI, a helpful, clear, and concise assistant."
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
