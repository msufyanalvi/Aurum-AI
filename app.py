
import streamlit as st
import db
import html
from pathlib import Path
from io import BytesIO
from datetime import datetime

from chatbot import stream_chat_with_ai

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch


# ==========================================
# 1. PAGE SETTINGS
# ==========================================

IMAGE_PATH = Path(
    "images/luffy-gear-five-minimal-wallpaper-hd-818461 (1).jpg"
)

st.set_page_config(
    page_title="Monkey D. Luffy",
    page_icon=str(IMAGE_PATH) if IMAGE_PATH.exists() else "🏴‍☠️",
    layout="wide",
    initial_sidebar_state="expanded"
)

db.initialize_db()

AVATAR = str(IMAGE_PATH) if IMAGE_PATH.exists() else "🏴‍☠️"


# ==========================================
# 2. PROFESSIONAL CSS
# ==========================================

st.markdown("""
<style>

/* Main application */
.stApp {
    background: #ffffff;
    color: #202123;
    font-family: Inter, Segoe UI, sans-serif;
}

/* Desktop content width */
.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 6rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #f4f5f7;
    border-right: 1px solid #e7e7e7;
}

[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem;
}

/* Sidebar buttons */
[data-testid="stSidebar"] .stButton button {
    text-align: left;
    border: none;
    background: transparent;
    border-radius: 9px;
    color: #333333;
    padding: 9px 12px;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: #e7ebf1;
    color: #2563eb;
}

/* General buttons */
.stButton button {
    border-radius: 10px;
    border: 1px solid #e5e7eb;
    transition: all 0.2s ease;
}

.stButton button:hover {
    border-color: #2563eb;
    color: #2563eb;
}

/* Assistant chat bubble */
[data-testid="stChatMessage"] {
    background: #f5f6f8;
    border: 1px solid #eeeeef;
    border-radius: 18px;
    padding: 15px 18px;
    margin-bottom: 14px;
    gap: 12px;
}

/* Assistant text */
[data-testid="stChatMessage"] p {
    color: #202123;
    line-height: 1.7;
    font-size: 15px;
}

/* User bubble */
.user-bubble {
    background: #eaf2ff;
    color: #172554;
    border: 1px solid #d8e7ff;
    border-radius: 19px;
    border-bottom-right-radius: 5px;
    padding: 13px 18px;
    margin: 8px 0;
    width: fit-content;
    max-width: 100%;
    margin-left: auto;
    overflow-wrap: anywhere;
    line-height: 1.7;
    font-size: 15px;
}

/* User message column */
.user-message-column {
    width: 100%;
}

/* Chat input */
[data-testid="stChatInput"] {
    border: 1px solid #dedede;
    border-radius: 18px;
    background: white;
    box-shadow: 0 3px 15px rgba(0,0,0,0.04);
}

/* Input focus */
[data-testid="stChatInput"]:focus-within {
    border-color: #93b4f5;
}

/* Text inputs */
.stTextInput input,
.stTextArea textarea {
    border-radius: 10px;
}

/* Welcome screen */
.welcome-title {
    text-align: center;
    color: #202123;
    font-size: 27px;
    font-weight: 700;
    margin-top: 20px;
}

.welcome-subtitle {
    text-align: center;
    color: #777777;
    font-size: 14px;
}

/* Dividers */
hr {
    border-color: #eeeeee;
}

/* Hide unnecessary Streamlit elements */
footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

[data-testid="stToolbar"] {
    visibility: hidden;
}

/* Smaller screens */
@media (max-width: 768px) {
    .block-container {
        padding-left: 12px;
        padding-right: 12px;
    }

    .user-bubble {
        font-size: 14px;
        padding: 10px 13px;
    }

    [data-testid="stChatMessage"] {
        padding: 10px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. SESSION STATE
# ==========================================

if "chat_id" not in st.session_state:
    st.session_state.chat_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "edit_message_index" not in st.session_state:
    st.session_state.edit_message_index = None


# ==========================================
# 4. CHAT FUNCTIONS
# ==========================================

def start_new_chat():

    new_chat_id = db.create_chat("New Chat")

    st.session_state.chat_id = new_chat_id
    st.session_state.messages = []
    st.session_state.edit_message_index = None


def load_chat(chat_id):

    st.session_state.chat_id = chat_id

    saved_messages = db.get_messages(chat_id)

    st.session_state.messages = [
        {
            "role": role,
            "content": content
        }
        for role, content in saved_messages
    ]

    st.session_state.edit_message_index = None


def generate_response():

    try:

        # AI response always appears on LEFT
        with st.columns([5, 1])[0]:

            with st.chat_message(
                "assistant",
                avatar=AVATAR
            ):

                response_placeholder = st.empty()

                full_response = ""

                for part in stream_chat_with_ai(
                    st.session_state.messages
                ):

                    if part:

                        full_response += str(part)

                        response_placeholder.markdown(
                            full_response + "▌"
                        )

                response_placeholder.markdown(full_response)

        if full_response.strip():

            db.save_message(
                st.session_state.chat_id,
                "assistant",
                full_response
            )

            st.session_state.messages.append({
                "role": "assistant",
                "content": full_response
            })

        else:

            st.warning("AI ne empty response diya.")

    except Exception as error:

        st.error(f"AI Error: {error}")


# ==========================================
# 5. TXT EXPORT
# ==========================================

def make_txt(messages):

    conversation = "MONKEY D. LUFFY CONVERSATION\n"
    conversation += "=" * 45 + "\n\n"

    for message in messages:

        role = message["role"].upper()
        content = message["content"]

        conversation += f"{role}:\n{content}\n\n"
        conversation += "-" * 45 + "\n\n"

    return conversation


# ==========================================
# 6. PDF EXPORT
# ==========================================

def make_pdf(messages):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "LuffyTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#2563eb"),
        spaceAfter=18
    )

    user_style = ParagraphStyle(
        "UserMessage",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#1d4ed8"),
        spaceAfter=12
    )

    ai_style = ParagraphStyle(
        "AIMessage",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#202123"),
        spaceAfter=12
    )

    story = [
        Paragraph(
            "Monkey D. Luffy Conversation",
            title_style
        ),
        Paragraph(
            f"Exported: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            styles["Normal"]
        ),
        Spacer(1, 20)
    ]

    for message in messages:

        content = html.escape(message["content"])
        content = content.replace("\n", "<br/>")

        if message["role"] == "user":

            story.append(
                Paragraph("<b>You</b>", styles["Normal"])
            )

            story.append(
                Paragraph(content, user_style)
            )

        else:

            story.append(
                Paragraph(
                    "<b>Monkey D. Luffy AI</b>",
                    styles["Normal"]
                )
            )

            story.append(
                Paragraph(content, ai_style)
            )

        story.append(Spacer(1, 10))

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# 7. SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="padding: 5px 0 12px 0;">
        <h2 style="
            color: #2563eb;
            font-size: 23px;
            margin: 0;
            font-weight: 750;
        ">
            🏴‍☠️ Monkey D. Luffy
        </h2>
        <p style="
            color: #777;
            font-size: 13px;
            margin-top: 5px;
        ">
            Your personal AI assistant
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    if st.button("＋ New Chat", use_container_width=True):

        start_new_chat()
        st.rerun()

    st.divider()

    st.markdown("### 🔎 Search Chats")

    search_query = st.text_input(
        "Search",
        placeholder="Search conversations...",
        label_visibility="collapsed"
    )

    if search_query.strip():

        chats = db.search_chats(search_query.strip())

    else:

        chats = db.get_chats()

    st.markdown("### Recent Chats")

    if chats:

        for saved_chat_id, title in chats:

            if st.button(
                f"💬  {title}",
                key=f"open_{saved_chat_id}",
                use_container_width=True
            ):

                load_chat(saved_chat_id)
                st.rerun()

    else:

        st.caption("No conversations found.")

    st.divider()

    if st.session_state.chat_id is not None:

        st.markdown("### Chat Settings")

        current_title = "New Chat"

        for saved_chat_id, title in db.get_chats():

            if saved_chat_id == st.session_state.chat_id:

                current_title = title
                break

        new_title = st.text_input(
            "Conversation name",
            value=current_title,
            key=f"rename_{st.session_state.chat_id}"
        )

        if st.button("Save Name", use_container_width=True):

            if new_title.strip():

                db.rename_chat(
                    st.session_state.chat_id,
                    new_title.strip()
                )

                st.success("Name updated!")
                st.rerun()

        if st.button("🧹 Clear Current Chat", use_container_width=True):

            db.clear_messages(st.session_state.chat_id)

            st.session_state.messages = []
            st.session_state.edit_message_index = None

            st.rerun()

        if st.button("🗑️ Delete Current Chat", use_container_width=True):

            db.delete_chat(st.session_state.chat_id)

            st.session_state.chat_id = None
            st.session_state.messages = []
            st.session_state.edit_message_index = None

            st.rerun()

    st.divider()

    st.caption("⚡ Powered by Groq AI")


# ==========================================
# 8. CREATE CHAT IF NEEDED
# ==========================================

if st.session_state.chat_id is None:

    start_new_chat()


# ==========================================
# 9. WELCOME SCREEN
# ==========================================

if not st.session_state.messages:

    st.markdown("<br><br>", unsafe_allow_html=True)

    if IMAGE_PATH.exists():

        left, center, right = st.columns([1, 2, 1])

        with center:

            st.image(
                str(IMAGE_PATH),
                width=350
            )

        st.markdown(
            '<div class="welcome-title">Monkey D. Luffy</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="welcome-subtitle">Your AI adventure starts here.</div>',
            unsafe_allow_html=True
        )

    else:

        st.warning("Luffy image not found. Check your images folder.")


# ==========================================
# 10. DISPLAY MESSAGES
# ==========================================

latest_user_index = None

for index, message in enumerate(st.session_state.messages):

    if message["role"] == "user":
        latest_user_index = index


for index, message in enumerate(st.session_state.messages):

    role = message["role"]
    content = message["content"]

    if role == "user":

        # USER MESSAGE: RIGHT SIDE
        left, right = st.columns([1, 5])

        with right:

            st.markdown(
                '<div class="user-bubble">'
                + html.escape(content).replace("\n", "<br/>")
                + '</div>',
                unsafe_allow_html=True
            )

            if index == latest_user_index:

                if st.button(
                    "✏️ Edit Message",
                    key=f"edit_{index}"
                ):

                    st.session_state.edit_message_index = index
                    st.rerun()

    else:

        # AI MESSAGE: LEFT SIDE WITH LUFFY IMAGE
        left, right = st.columns([5, 1])

        with left:

            with st.chat_message(
                "assistant",
                avatar=AVATAR
            ):

                st.markdown(content)


# ==========================================
# 11. EDIT MESSAGE
# ==========================================

edit_index = st.session_state.edit_message_index

if edit_index is not None:

    st.divider()

    st.markdown("### ✏️ Edit Your Message")

    old_message = st.session_state.messages[edit_index]["content"]

    with st.form("edit_message_form"):

        edited_message = st.text_area(
            "Your message",
            value=old_message,
            height=120
        )

        save_edit = st.form_submit_button("Save & Regenerate")
        cancel_edit = st.form_submit_button("Cancel")

    if cancel_edit:

        st.session_state.edit_message_index = None
        st.rerun()

    if save_edit:

        if edited_message.strip():

            db.update_message(
                st.session_state.chat_id,
                edit_index,
                edited_message.strip()
            )

            st.session_state.messages[edit_index]["content"] = (
                edited_message.strip()
            )

            if (
                st.session_state.messages
                and st.session_state.messages[-1]["role"] == "assistant"
            ):

                db.delete_last_assistant_message(
                    st.session_state.chat_id
                )

                st.session_state.messages.pop()

            st.session_state.edit_message_index = None
            st.rerun()


# ==========================================
# 12. CHAT INPUT
# ==========================================

user_input = st.chat_input(
    "Message Monkey D. Luffy..."
)

if user_input:

    if len(st.session_state.messages) == 0:

        db.rename_chat(
            st.session_state.chat_id,
            user_input.strip()[:40]
        )

    db.save_message(
        st.session_state.chat_id,
        "user",
        user_input
    )

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    generate_response()

    st.rerun()


# ==========================================
# 13. REGENERATE RESPONSE
# ==========================================

if (
    st.session_state.messages
    and st.session_state.messages[-1]["role"] == "assistant"
):

    if st.button("🔄 Regenerate Response"):

        db.delete_last_assistant_message(
            st.session_state.chat_id
        )

        st.session_state.messages.pop()

        generate_response()

        st.rerun()


# ==========================================
# 14. DOWNLOAD CONVERSATION
# ==========================================

if st.session_state.messages:

    st.divider()

    st.markdown("### 📥 Export Conversation")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "📄 Download TXT",
            data=make_txt(st.session_state.messages),
            file_name="Monkey_D_Luffy_Conversation.txt",
            mime="text/plain",
            use_container_width=True
        )

    with col2:

        try:

            st.download_button(
                "📕 Download PDF",
                data=make_pdf(st.session_state.messages),
                file_name="Monkey_D_Luffy_Conversation.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as error:

            st.error(f"PDF Error: {error}")
