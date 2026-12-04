
import streamlit as st
import db
import io
import html
import base64

from pathlib import Path
from chatbot import stream_chat_with_ai
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4


# ==========================================
# PAGE SETTINGS
# ==========================================

BASE_DIR = Path(__file__).parent

IMAGE_PATH = (
    BASE_DIR
    / "images"
    / "luffy-gear-five-minimal-wallpaper-hd-818461 (1).jpg"
)

st.set_page_config(
    page_title="Monkey D. Luffy",
    page_icon="🏴‍☠️",
    layout="wide"
)

db.initialize_db()


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "chat_id": None,
    "messages": [],
    "last_error": None,
    "pending_response": False,
    "editing_message_index": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# IMAGE FUNCTIONS
# ==========================================

def get_image_base64():

    if not IMAGE_PATH.exists():
        return None

    with open(IMAGE_PATH, "rb") as image_file:
        return base64.b64encode(
            image_file.read()
        ).decode()


IMAGE_BASE64 = get_image_base64()


def show_luffy_avatar():

    if IMAGE_BASE64:

        st.markdown(
            f"""
            <div class="luffy-avatar">
                <img src="data:image/jpeg;base64,{IMAGE_BASE64}">
            </div>
            """,
            unsafe_allow_html=True
        )

    else:
        st.markdown("🏴‍☠️")


# ==========================================
# CHAT FUNCTIONS
# ==========================================

def start_new_chat():

    st.session_state.chat_id = None
    st.session_state.messages = []
    st.session_state.last_error = None
    st.session_state.pending_response = False
    st.session_state.editing_message_index = None


def load_chat(chat_id):

    saved_messages = db.get_messages(chat_id)

    st.session_state.chat_id = chat_id

    st.session_state.messages = [
        {
            "role": role,
            "content": content
        }
        for role, content in saved_messages
        if role in ["user", "assistant"]
    ]

    st.session_state.last_error = None
    st.session_state.pending_response = False
    st.session_state.editing_message_index = None


def generate_response():

    reply = ""

    avatar_col, response_col = st.columns(
        [0.65, 9.35],
        gap="small"
    )

    with avatar_col:
        show_luffy_avatar()

    with response_col:

        reply_placeholder = st.empty()

        for part in stream_chat_with_ai(
            st.session_state.messages
        ):

            reply += str(part)

            reply_placeholder.markdown(
                reply + "▌"
            )

        if not reply.strip():

            raise ValueError(
                "AI returned an empty response."
            )

        reply_placeholder.markdown(reply)

    db.save_message(
        st.session_state.chat_id,
        "assistant",
        reply
    )

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })


# ==========================================
# PDF EXPORT
# ==========================================

def make_pdf(messages):

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph(
            "Monkey D. Luffy Conversation",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 20))

    for message in messages:

        role = message["role"].capitalize()
        content = message["content"]

        safe_content = (
            html.escape(content)
            .replace("\n", "<br/>")
        )

        story.append(
            Paragraph(
                f"<b>{role}</b>",
                styles["Heading3"]
            )
        )

        story.append(
            Paragraph(
                safe_content,
                styles["BodyText"]
            )
        )

        story.append(Spacer(1, 15))

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# BACKGROUND IMAGE
# ==========================================

BACKGROUND_CSS = ""

if IMAGE_BASE64:

    BACKGROUND_CSS = f"""
    .stApp::before {{
        content: "";
        position: fixed;
        inset: 0;
        z-index: 0;
        pointer-events: none;
        background-image: url(
            "data:image/jpeg;base64,{IMAGE_BASE64}"
        );
        background-repeat: no-repeat;
        background-position: center center;
        background-size: cover;
        opacity: 0.075;
    }}
    """


# ==========================================
# PROFESSIONAL DESIGN
# ==========================================

st.markdown(
    f"""
    <style>

    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    /* MAIN APP */

    .stApp {{
        background: #ffffff;
        color: #202123;
        font-family: 'Inter', sans-serif;
    }}

    {BACKGROUND_CSS}

    [data-testid="stMain"] {{
        position: relative;
        z-index: 1;
    }}

    [data-testid="stMainBlockContainer"] {{
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 7rem;
    }}

    header[data-testid="stHeader"] {{
        background: rgba(255,255,255,0.92);
    }}

    h1, h2, h3 {{
        color: #202123;
    }}

    p, li {{
        line-height: 1.75;
    }}

    /* SIDEBAR */

    section[data-testid="stSidebar"] {{
        background: #f7f8fa;
        border-right: 1px solid #e8ebf0;
    }}

    section[data-testid="stSidebar"] > div {{
        background: #f7f8fa;
    }}

    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
        padding: 18px 14px;
    }}

    /* HAMBURGER MENU */

    [data-testid="stSidebarCollapsedControl"] button,
    [data-testid="stSidebarCollapseButton"] button {{
        background: #ffffff !important;
        border: 1px solid #e5e7eb !important;
        border-radius: 10px !important;
        width: 38px !important;
        height: 38px !important;
        min-width: 38px !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05) !important;
    }}

    /* SIDEBAR BRAND */

    .sidebar-brand {{
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 10px 5px 18px 5px;
    }}

    .brand-icon {{
        width: 42px;
        height: 42px;
        border-radius: 13px;
        background: #2563eb;
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 23px;
        flex-shrink: 0;
    }}

    .brand-title {{
        font-size: 17px;
        font-weight: 750;
        color: #202123;
    }}

    .brand-subtitle {{
        font-size: 11px;
        color: #8b929e;
        margin-top: 3px;
    }}

    .sidebar-section-title {{
        color: #858d9a;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin: 17px 0 9px 5px;
    }}

    /* SIDEBAR BUTTONS */

    section[data-testid="stSidebar"] .stButton > button {{
        width: 100%;
        border: 1px solid #e5e8ee;
        border-radius: 10px;
        background: #ffffff;
        color: #343a46;
        padding: 9px 12px;
        font-size: 13px;
        font-weight: 500;
        transition: all 0.2s ease;
    }}

    section[data-testid="stSidebar"] .stButton > button:hover {{
        background: #edf4ff;
        color: #2563eb;
        border-color: #bfd5ff;
    }}

    section[data-testid="stSidebar"]
    [class*="st-key-new_chat"] button {{
        background: #2563eb !important;
        color: #ffffff !important;
        border: 1px solid #2563eb !important;
        font-weight: 600 !important;
        padding: 11px !important;
    }}

    section[data-testid="stSidebar"]
    [class*="st-key-new_chat"] button:hover {{
        background: #1d4ed8 !important;
    }}

    /* SEARCH */

    section[data-testid="stSidebar"] input {{
        border-radius: 10px !important;
        border: 1px solid #e1e5ec !important;
        background: #ffffff !important;
        font-size: 13px !important;
    }}

    /* CHAT HISTORY */

    section[data-testid="stSidebar"] [data-testid="stExpander"] {{
        background: #ffffff;
        border: 1px solid #e8ebf0;
        border-radius: 10px;
        margin-bottom: 7px;
    }}

    section[data-testid="stSidebar"] [data-testid="stExpander"] summary {{
        font-size: 13px;
        font-weight: 500;
        color: #343a46;
    }}

    /* LUFFY AVATAR */

    .luffy-avatar {{
        width: 42px;
        height: 42px;
        border-radius: 50%;
        overflow: hidden;
        border: 2px solid #e5e7eb;
        flex-shrink: 0;
        margin-top: 3px;
    }}

    .luffy-avatar img {{
        width: 100%;
        height: 100%;
        object-fit: cover;
        border-radius: 50%;
        display: block;
    }}

    /* USER MESSAGE */

    .user-message-row {{
        display: flex;
        justify-content: flex-end;
        width: 100%;
        margin: 12px 0;
    }}

    .user-bubble {{
        display: inline-block;
        background: #2563eb;
        color: #ffffff;
        padding: 12px 18px;
        border-radius: 20px 20px 5px 20px;
        max-width: 100%;
        width: fit-content;
        overflow-wrap: anywhere;
        line-height: 1.6;
        font-size: 15px;
        margin-left: auto;
    }}

    /* EDIT AND REGENERATE ICONS */

    [class*="st-key-edit_control"] button,
    [class*="st-key-small_regenerate"] button {{
        width: 27px !important;
        min-width: 27px !important;
        height: 25px !important;
        min-height: 25px !important;
        padding: 0 !important;
        border: none !important;
        border-radius: 50% !important;
        background: transparent !important;
        color: #a0a6b1 !important;
        font-size: 16px !important;
        line-height: 1 !important;
        box-shadow: none !important;
    }}

    [class*="st-key-edit_control"] button:hover,
    [class*="st-key-small_regenerate"] button:hover {{
        background: #edf4ff !important;
        color: #2563eb !important;
    }}

    /* EDIT AREA */

    [class*="st-key-edit_area"] {{
        background: #f8fafc;
        border: 1px solid #e5eaf2;
        border-radius: 12px;
        padding: 12px;
        margin: 8px 0 12px 0;
    }}

    /* =================================
       PROFESSIONAL MESSAGE BAR
    ================================= */

    [data-testid="stChatInput"] {{
        background: #ffffff !important;
        border: 1px solid #dce3ee !important;
        border-radius: 22px !important;
        padding: 5px 8px !important;
        box-shadow: 0 5px 22px rgba(15, 23, 42, 0.07) !important;
        transition: all 0.2s ease !important;
    }}

    [data-testid="stChatInput"]:focus-within {{
        border: 1px solid #8bb8f9 !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.08) !important;
    }}

    [data-testid="stChatInput"] textarea {{
        color: #202123 !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 15px !important;
        line-height: 1.5 !important;
        padding: 12px 10px !important;
    }}

    [data-testid="stChatInput"] textarea::placeholder {{
        color: #9ca3af !important;
    }}

    [data-testid="stChatInput"] button {{
        background: #2563eb !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 13px !important;
        width: 38px !important;
        height: 38px !important;
        min-width: 38px !important;
        transition: all 0.2s ease !important;
    }}

    [data-testid="stChatInput"] button:hover {{
        background: #1d4ed8 !important;
        transform: translateY(-1px);
    }}

    [data-testid="stChatInput"] button:disabled {{
        background: #cbd5e1 !important;
        color: #ffffff !important;
    }}

    /* CODE BLOCKS */

    .stMarkdown pre {{
        border-radius: 12px;
        border: 1px solid #e5e7eb;
    }}

    .stMarkdown table {{
        width: 100%;
    }}

    hr {{
        border-color: #e8ebf0;
    }}

    /* MOBILE */

    @media (max-width: 700px) {{

        [data-testid="stMainBlockContainer"] {{
            padding-left: 1rem;
            padding-right: 1rem;
        }}

        .user-bubble {{
            font-size: 14px;
        }}

        .luffy-avatar {{
            width: 36px;
            height: 36px;
        }}

        [data-testid="stChatInput"] {{
            border-radius: 18px !important;
        }}

    }}

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# SIDEBAR MENU
# ==========================================

with st.sidebar:

    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-icon">🏴‍☠️</div>
            <div>
                <div class="brand-title">Monkey D. Luffy</div>
                <div class="brand-subtitle">
                    Your Personal AI Assistant
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.button(
        "＋  New Chat",
        key="new_chat",
        use_container_width=True,
        on_click=start_new_chat
    )

    if st.session_state.messages:

        st.markdown(
            '<div class="sidebar-section-title">Chat Tools</div>',
            unsafe_allow_html=True
        )

        if st.button(
            "🗑  Clear Current Chat",
            use_container_width=True
        ):

            db.clear_messages(
                st.session_state.chat_id
            )

            start_new_chat()
            st.rerun()

        chat_text = "MONKEY D. LUFFY CONVERSATION\n\n"

        for message in st.session_state.messages:

            chat_text += (
                f"{message['role'].upper()}:\n"
                f"{message['content']}\n\n"
            )

        st.download_button(
            "⬇  Download TXT",
            data=chat_text,
            file_name="Monkey_D_Luffy_Conversation.txt",
            mime="text/plain",
            use_container_width=True
        )

        st.download_button(
            "📄  Download PDF",
            data=make_pdf(
                st.session_state.messages
            ),
            file_name="Monkey_D_Luffy_Conversation.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    st.divider()

    st.markdown(
        '<div class="sidebar-section-title">Recent Conversations</div>',
        unsafe_allow_html=True
    )

    search_query = st.text_input(
        "Search",
        placeholder="🔍  Search conversations...",
        label_visibility="collapsed"
    )

    if search_query.strip():
        chats = db.search_chats(search_query)
    else:
        chats = db.get_chats()

    if not chats:
        st.caption("Your conversations will appear here.")

    for saved_chat_id, title in chats:

        with st.expander(f"💬  {title}"):

            if st.button(
                "Open Conversation",
                key=f"open_{saved_chat_id}",
                use_container_width=True
            ):

                load_chat(saved_chat_id)
                st.rerun()

            new_title = st.text_input(
                "Conversation name",
                value=title,
                key=f"title_{saved_chat_id}"
            )

            if st.button(
                "Save Name",
                key=f"save_{saved_chat_id}",
                use_container_width=True
            ):

                if new_title.strip():

                    db.rename_chat(
                        saved_chat_id,
                        new_title.strip()
                    )

                    st.rerun()

                else:
                    st.warning("Enter a conversation name.")

            if st.button(
                "Delete Conversation",
                key=f"delete_{saved_chat_id}",
                use_container_width=True
            ):

                db.delete_chat(saved_chat_id)

                if st.session_state.chat_id == saved_chat_id:
                    start_new_chat()

                st.rerun()

    st.divider()

    st.markdown(
        """
        <div style="
            text-align:center;
            padding:8px 0;
            color:#9ca3af;
            font-size:11px;
        ">
            <b style="color:#64748b;">MONKEY D. LUFFY AI</b>
            <br>
            Powered by Groq
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# WELCOME SCREEN
# ==========================================

if not st.session_state.messages:

    if IMAGE_PATH.exists():

        left, center, right = st.columns([1, 2, 1])

        with center:

            st.image(
                str(IMAGE_PATH),
                use_container_width=True
            )

    else:

        st.warning(
            "Luffy image was not found in the images folder."
        )


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

for index, message in enumerate(
    st.session_state.messages
):

    # USER MESSAGE

    if message["role"] == "user":

        left_space, message_col = st.columns([5.5, 4.5])

        with message_col:

            safe_message = (
                html.escape(message["content"])
                .replace("\n", "<br>")
            )

            st.markdown(
                f"""
                <div class="user-message-row">
                    <div class="user-bubble">
                        {safe_message}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            edit_col, empty_col = st.columns([0.5, 9.5])

            with edit_col:

                with st.container(
                    key=f"edit_control_{index}"
                ):

                    if st.button(
                        "✎",
                        key=f"edit_icon_{index}",
                        help="Edit message"
                    ):

                        st.session_state.editing_message_index = index
                        st.rerun()

            if st.session_state.editing_message_index == index:

                with st.container(
                    key=f"edit_area_{index}"
                ):

                    edited_text = st.text_area(
                        "Edit your message",
                        value=message["content"],
                        key=f"edit_text_{index}"
                    )

                    save_col, cancel_col = st.columns(2)

                    with save_col:

                        if st.button(
                            "Save & Regenerate",
                            key=f"save_edit_{index}",
                            use_container_width=True
                        ):

                            if edited_text.strip():

                                try:

                                    db.update_message(
                                        st.session_state.chat_id,
                                        index,
                                        edited_text.strip()
                                    )

                                    st.session_state.messages = (
                                        st.session_state.messages[:index]
                                        + [{
                                            "role": "user",
                                            "content": edited_text.strip()
                                        }]
                                    )

                                    st.session_state.editing_message_index = None
                                    st.session_state.pending_response = True
                                    st.session_state.last_error = None

                                    st.rerun()

                                except Exception as error:

                                    st.error(
                                        f"Edit failed: {error}"
                                    )

                    with cancel_col:

                        if st.button(
                            "Cancel",
                            key=f"cancel_edit_{index}",
                            use_container_width=True
                        ):

                            st.session_state.editing_message_index = None
                            st.rerun()

    # AI MESSAGE

    elif message["role"] == "assistant":

        avatar_col, response_col = st.columns(
            [0.65, 9.35],
            gap="small"
        )

        with avatar_col:
            show_luffy_avatar()

        with response_col:

            st.markdown(message["content"])

            is_latest = (
                index == len(st.session_state.messages) - 1
            )

            if is_latest:

                with st.container(
                    key=f"small_regenerate_{index}"
                ):

                    regenerate_clicked = st.button(
                        "↻",
                        key=f"regenerate_{index}",
                        help="Regenerate response"
                    )

                if regenerate_clicked:

                    try:

                        db.delete_last_assistant_message(
                            st.session_state.chat_id
                        )

                        st.session_state.messages.pop()

                        st.session_state.pending_response = True
                        st.session_state.last_error = None

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Regeneration failed: {error}"
                        )


# ==========================================
# GENERATE RESPONSE AFTER USER MESSAGE
# ==========================================

if st.session_state.pending_response:

    st.session_state.pending_response = False

    try:

        generate_response()

        st.session_state.last_error = None

    except Exception as error:

        st.session_state.last_error = str(error)

    st.rerun()


# ==========================================
# SHOW ERRORS
# ==========================================

if st.session_state.last_error:

    st.error(
        st.session_state.last_error
    )


# ==========================================
# CHAT INPUT
# ==========================================

user_input = st.chat_input(
    "Message Monkey D. Luffy..."
)

if user_input:

    clean_input = user_input.strip()

    if not clean_input:
        st.stop()

    if st.session_state.chat_id is None:

        st.session_state.chat_id = db.create_chat(
            clean_input[:40]
        )

    current_chat_id = st.session_state.chat_id

    # Save and display user message first
    st.session_state.messages.append({
        "role": "user",
        "content": clean_input
    })

    db.save_message(
        current_chat_id,
        "user",
        clean_input
    )

    # Generate AI response on the next run
    st.session_state.pending_response = True
    st.session_state.last_error = None

    st.rerun()
