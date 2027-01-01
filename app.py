from io import BytesIO
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image

st.set_page_config(
    page_title="Nexus AI",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Exact ChatGPT Interface CSS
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
        border: 1px solid #383838 !important;
        border-radius: 10px !important;
        text-align: left !important;
    }
    [data-testid="stSidebar"] button:hover {
        background-color: #2f2f2f !important;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
        background-color: #2f2f2f !important;
        border-radius: 20px !important;
        padding: 12px 18px !important;
        margin-left: auto !important;
        max-width: 75% !important;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {
        background-color: transparent !important;
        padding: 10px 0px !important;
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
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar Controls
with st.sidebar:
    st.markdown("### 💠 Nexus AI")
    if st.button("＋  New chat", use_container_width=True):
        st.session_state.nexus_messages = []
        st.rerun()

    st.divider()
    mode = st.radio(
        "Mode",
        ["💬 Auto (Chat, Create & Edit)", "🎨 Force Picture Mode"],
        index=0,
    )
    model_choice = st.selectbox(
        "Text Model",
        [
            "gemini-2.5-flash",
            "gemini-2.5-flash-lite",
            "gemini-2.5-pro",
        ],
        index=0,
    )
    aspect_ratio = st.selectbox(
        "Picture Shape",
        ["1:1", "16:9", "9:16", "4:3", "3:4"],
        index=0,
    )

    api_key = st.secrets.get("GEMINI_API_KEY", "")
    if not api_key:
        api_key = st.text_input("Gemini API Key", type="password")

if "nexus_messages" not in st.session_state:
    st.session_state.nexus_messages = []

if len(st.session_state.nexus_messages) == 0:
    st.markdown(
        """
        <div style="text-align: center; margin-top: 20vh; margin-bottom: 2vh;">
            <h1 style="color: #ececec; font-weight: 600; font-size: 2rem; letter-spacing: -0.5px;">
                What can I help with?
            </h1>
            <p style="color: #9b9b9b; font-size: 0.9rem;">
                Chat, generate pictures, or upload a photo and say "add a ball"
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Render Chat History
for idx, msg in enumerate(st.session_state.nexus_messages):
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
                key=f"dl_{idx}",
            )

# Clean image attachment bar right above the chat input (works great on Android!)
uploaded_file = st.file_uploader(
    "📎 Attach photo (ask a question about it, or say 'add a ball' to edit it)",
    type=["png", "jpg", "jpeg", "webp"],
)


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

    # If user uploaded a photo, detect editing commands like "add a ball"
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
        pil_ref = Image.open(BytesIO(ref_bytes))
        contents.append(pil_ref)
    contents.append(prompt_text)

    config_args = {"response_modalities": ["IMAGE"]}
    # Keep original photo proportions when editing, or use selected ratio for new images
    if not ref_bytes:
        config_args["image_config"] = types.ImageConfig(
            aspect_ratio=ratio,
            image_size="2K",
        )
    else:
        config_args["image_config"] = types.ImageConfig(image_size="2K")

    response = client.models.generate_content(
        model="gemini-3.1-flash-image",
        contents=contents,
        config=types.GenerateContentConfig(**config_args),
    )
    for part in response.candidates[0].content.parts:
        if part.inline_data:
            img = Image.open(BytesIO(part.inline_data.data))
            buf = BytesIO()
            img.save(buf, format="PNG")
            return buf.getvalue()
    raise RuntimeError("No image data returned by the model.")


prompt = st.chat_input("Message Nexus AI")

if prompt:
    if not api_key:
        st.error("Add GEMINI_API_KEY in Streamlit Secrets (or open the sidebar to paste it).")
        st.stop()

    img_bytes = uploaded_file.getvalue() if uploaded_file else None
    st.session_state.nexus_messages.append(
        {"role": "user", "content": prompt, "image": img_bytes}
    )

    with st.chat_message("user"):
        if img_bytes:
            st.image(img_bytes, width=280)
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            client = genai.Client(api_key=api_key)
            do_image = (mode == "🎨 Force Picture Mode") or wants_picture_output(
                prompt, img_bytes is not None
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
                st.session_state.nexus_messages.append(
                    {
                        "role": "assistant",
                        "content": "",
                        "generated_img": hd_png,
                    }
                )
                st.rerun()
            else:
                contents = []
                for m in st.session_state.nexus_messages[-12:]:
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

                def stream_reply():
                    for chunk in client.models.generate_content_stream(
                        model=model_choice,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            system_instruction="You are Nexus AI, a helpful, clear, and concise assistant."
                        ),
                    ):
                        if chunk.text:
                            yield chunk.text

                reply = st.write_stream(stream_reply())
                st.session_state.nexus_messages.append(
                    {"role": "assistant", "content": reply}
                )
                st.rerun()
        except Exception as e:
            st.error(f"Error: {e}")
