
import streamlit as st
import db
import html
from pathlib import Path
from io import BytesIO
from datetime import datetime
from chatbot import stream_chat_with_ai

# PDF libraries
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch


# ==========================================
# 1. PAGE SETTINGS
# ==========================================

IMAGE_PATH = Path("images/luffy-gear-five-minimal-wallpaper-hd-818461 (1).jpg")

st.set_page_config(
    page_title="Monkey D. Luffy",
    page_icon=str(IMAGE_PATH) if IMAGE_PATH.exists() else "🏴‍☠️",
    layout="wide"
)

db.initialize_db()


# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: #ffffff;
    color: #202123;
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #f3f4f6;
    border-right: 1px solid #e5e7eb;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #202123;
}

/* Buttons */
.stButton button {
    border-radius: 10px;
    border: 1px solid #e5e7eb;
    transition: 0.2s ease;
    font-weight: 500;
}

.stButton button:hover {
    border-color: #2563eb;
    color: #2563eb;
}

/* Chat message spacing */
.chat-row {
    width: 100%;
    margin-top: 12px;
    margin-bottom: 12px;
}

/* User bubble */
.user-bubble {
    background-color: #e8f1ff;
    border: 1px solid #d6e6ff;
    border-radius: 18px;
    padding: 13px 17px;
    color: #172554;
    overflow-wrap: anywhere;
}

/* Assistant bubble */
.assistant-bubble {
    background-color: #f7f7f8;
    border: 1px solid #eeeeef;
    border-radius: 18px;
    padding: 13px 17px;
    color: #202123;
    overflow-wrap: anywhere;
}

/* Chat input */
[data-testid="stChatInput"] {
    border-radius: 15px;
}

/* Text area */
textarea {
    border-radius: 10px !important;
}

/* Hide Streamlit footer and toolbar */
footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

[data-testid="stToolbar"] {
    visibility: hidden;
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

if "last_error" not in st.session_state:
    st.session_state.last_error = None


# ==========================================
# 4. CHAT FUNCTIONS
# ==========================================

def start_new_chat():
    """Create a new conversation."""

    new_chat_id = db.create_chat("New Chat")

    st.session_state.chat_id = new_chat_id
    st.session_state.messages = []
    st.session_state.edit_message_index = None
    st.session_state.last_error = None


def load_chat(chat_id):
    """Load a saved conversation."""

    st.session_state.chat_id = chat_id

    saved_messages = db.get_messages(chat_id)

    st.session_state.messages = [
        {"role": role, "content": content}
        for role, content in saved_messages
    ]

    st.session_state.edit_message_index = None
    st.session_state.last_error = None


def generate_response():
    """Generate and save AI response."""

    try:
        with st.chat_message("assistant"):
            response_placeholder = st.empty()

            full_response = ""

            for part in stream_chat_with_ai(st.session_state.messages):
                if part:
                    full_response += str(part)
                    response_placeholder.markdown(full_response + "▌")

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
            st.session_state.last_error = "AI ne empty response diya."

    except Exception as e:
        st.session_state.last_error = str(e)
        st.error(f"AI Error: {e}")


# ==========================================
# 5. TXT DOWNLOAD
# ==========================================

def make_txt(messages):

    conversation = "MONKEY D. LUFFY CONVERSATION\n"
    conversation += "=" * 40 + "\n\n"

    for message in messages:

        role = message["role"].upper()
        content = message["content"]

        conversation += f"{role}:\n{content}\n\n"
        conversation += "-" * 40 + "\n\n"

    return conversation


# ==========================================
# 6. PDF DOWNLOAD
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
        "CustomTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#2563eb"),
        spaceAfter=20
    )

    user_style = ParagraphStyle(
        "UserStyle",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#1d4ed8"),
        spaceAfter=10
    )

    assistant_style = ParagraphStyle(
        "AssistantStyle",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#202123"),
        spaceAfter=10
    )

    story = []

    story.append(
        Paragraph("Monkey D. Luffy Conversation", title_style)
    )

    story.append(
        Paragraph(
            f"Exported: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 20))

    for message in messages:

        role = message["role"]
        content = html.escape(message["content"])

        content = content.replace("\n", "<br/>")

        if role == "user":
            heading = "<b>You</b>"
            style = user_style
        else:
            heading = "<b>Monkey D. Luffy AI</b>"
            style = assistant_style

        story.append(Paragraph(heading, styles["Normal"]))
        story.append(Paragraph(content, style))
        story.append(Spacer(1, 12))

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# 7. SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(
        """
        <h2 style="color:#2563eb; margin-bottom:0;">
            🏴‍☠️ Monkey D. Luffy
        </h2>
        """,
        unsafe_allow_html=True
    )

    st.caption("Your personal AI assistant")

    st.divider()

    # New chat
    if st.button("＋ New Chat", use_container_width=True):

        start_new_chat()
        st.rerun()

    st.divider()

    # Search conversations
    st.markdown("### 🔎 Search Conversations")

    search_query = st.text_input(
        "Search",
        placeholder="Search your chats...",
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
                f"💬 {title}",
                key=f"open_chat_{saved_chat_id}",
                use_container_width=True
            ):

                load_chat(saved_chat_id)
                st.rerun()

    else:
        st.caption("No conversations found.")

    st.divider()

    # Current chat controls
    if st.session_state.chat_id is not None:

        st.markdown("### Chat Settings")

        current_chats = db.get_chats()

        current_title = "New Chat"

        for saved_chat_id, title in current_chats:
            if saved_chat_id == st.session_state.chat_id:
                current_title = title
                break

        # Rename chat
        new_title = st.text_input(
            "Rename Conversation",
            value=current_title,
            key=f"rename_input_{st.session_state.chat_id}"
        )

        if st.button("Save Name", use_container_width=True):

            if new_title.strip():
                db.rename_chat(
                    st.session_state.chat_id,
                    new_title.strip()
                )

                st.success("Chat name updated!")
                st.rerun()

        # Clear chat
        if st.button("🧹 Clear Current Chat", use_container_width=True):

            db.clear_messages(st.session_state.chat_id)

            st.session_state.messages = []
            st.session_state.edit_message_index = None

            st.rerun()

        # Delete chat
        if st.button("🗑️ Delete Current Chat", use_container_width=True):

            db.delete_chat(st.session_state.chat_id)

            st.session_state.chat_id = None
            st.session_state.messages = []
            st.session_state.edit_message_index = None

            st.rerun()

    st.divider()

    st.caption("Powered by Groq AI")


# ==========================================
# 8. MAIN CHAT AREA
# ==========================================

# Create first chat if needed
if st.session_state.chat_id is None:
    start_new_chat()


# ==========================================
# 9. WELCOME SCREEN
# ==========================================

if not st.session_state.messages:

    if IMAGE_PATH.exists():

        left, center, right = st.columns([1, 2, 1])

        with center:
            st.markdown("<br><br>", unsafe_allow_html=True)

            st.image(
                str(IMAGE_PATH),
                width=300
            )

    else:

        st.warning(
            "Luffy image not found. Please check the images folder."
        )


# ==========================================
# 10. DISPLAY CHAT MESSAGES
# ==========================================

latest_user_index = None

for index, message in enumerate(st.session_state.messages):

    if message["role"] == "user":
        latest_user_index = index


for index, message in enumerate(st.session_state.messages):

    role = message["role"]
    content = message["content"]

    if role == "user":

        left, right = st.columns([1, 4])

        with right:

            st.markdown(
                '<div class="user-bubble">',
                unsafe_allow_html=True
            )

            st.markdown(content)

            st.markdown(
                '</div>',
                unsafe_allow_html=True
            )

            # Edit latest user message
            if index == latest_user_index:

                if st.button(
                    "✏️ Edit Message",
                    key=f"edit_{index}"
                ):

                    st.session_state.edit_message_index = index
                    st.rerun()

    else:

        left, right = st.columns([4, 1])

        with left:

            st.markdown(
                '<div class="assistant-bubble">',
                unsafe_allow_html=True
            )

            st.markdown(content)

            st.markdown(
                '</div>',
                unsafe_allow_html=True
            )


# ==========================================
# 11. EDIT MESSAGE AND REGENERATE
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

        save_edit = st.form_submit_button(
            "Save & Regenerate",
            use_container_width=True
        )

        cancel_edit = st.form_submit_button(
            "Cancel",
            use_container_width=True
        )

    if cancel_edit:

        st.session_state.edit_message_index = None
        st.rerun()

    if save_edit:

        if edited_message.strip():

            # Update message in database
            db.update_message(
                st.session_state.chat_id,
                edit_index,
                edited_message.strip()
            )

            # Update message in session
            st.session_state.messages[edit_index]["content"] = (
                edited_message.strip()
            )

            # Remove previous AI response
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

    # Save first message as chat title
    if len(st.session_state.messages) == 0:

        db.rename_chat(
            st.session_state.chat_id,
            user_input.strip()[:40]
        )

    # Save user message
    db.save_message(
        st.session_state.chat_id,
        "user",
        user_input
    )

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # Show user message
    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate AI response
    generate_response()

    st.rerun()


# ==========================================
# 13. REGENERATE LATEST AI RESPONSE
# ==========================================

if (
    st.session_state.messages
    and st.session_state.messages[-1]["role"] == "assistant"
):

    st.divider()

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

        txt_data = make_txt(st.session_state.messages)

        st.download_button(
            label="📄 Download TXT",
            data=txt_data,
            file_name="Monkey_D_Luffy_Conversation.txt",
            mime="text/plain",
            use_container_width=True
        )

    with col2:

        try:

            pdf_data = make_pdf(st.session_state.messages)

            st.download_button(
                label="📕 Download PDF",
                data=pdf_data,
                file_name="Monkey_D_Luffy_Conversation.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as e:

            st.error(f"PDF Error: {e}")
