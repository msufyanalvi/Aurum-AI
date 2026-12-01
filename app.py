
import streamlit as st
import db
import io
from pathlib import Path

from chatbot import stream_chat_with_ai
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4


# -------------------------------
# IMAGE SETTINGS
# -------------------------------

IMAGE_PATH = Path(
    "images/luffy-gear-five-minimal-wallpaper-hd-818461 (1).jpg"
)


# -------------------------------
# PAGE SETTINGS
# -------------------------------

st.set_page_config(
    page_title="Aurum AI",
    page_icon=str(IMAGE_PATH) if IMAGE_PATH.exists() else "🤖",
    layout="wide"
)

db.initialize_db()


# -------------------------------
# SESSION STATE
# -------------------------------

if "chat_id" not in st.session_state:
    st.session_state.chat_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_error" not in st.session_state:
    st.session_state.last_error = None

if "pending_regenerate" not in st.session_state:
    st.session_state.pending_regenerate = False


# -------------------------------
# CHAT FUNCTIONS
# -------------------------------

def start_new_chat():
    st.session_state.chat_id = None
    st.session_state.messages = []
    st.session_state.last_error = None
    st.session_state.pending_regenerate = False


def load_chat(chat_id):
    saved_messages = db.get_messages(chat_id)

    st.session_state.chat_id = chat_id

    st.session_state.messages = [
        {"role": role, "content": content}
        for role, content in saved_messages
        if role in ["user", "assistant"]
    ]

    st.session_state.last_error = None
    st.session_state.pending_regenerate = False


def generate_response():
    reply_placeholder = st.empty()
    reply = ""

    for part in stream_chat_with_ai(st.session_state.messages):
        reply += part
        reply_placeholder.markdown(reply + "▌")

    if not reply.strip():
        raise ValueError("AI returned an empty response.")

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


# -------------------------------
# PDF DOWNLOAD FUNCTION
# -------------------------------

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
        Paragraph("Aurum AI Conversation", styles["Title"])
    )

    story.append(Spacer(1, 20))

    for message in messages:
        role = message["role"].capitalize()
        content = message["content"]

        safe_content = (
            content.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br/>")
        )

        story.append(
            Paragraph(f"<b>{role}</b>", styles["Heading3"])
        )

        story.append(
            Paragraph(safe_content, styles["BodyText"])
        )

        story.append(Spacer(1, 15))

    document.build(story)
    buffer.seek(0)

    return buffer.getvalue()


# -------------------------------
# CUSTOM DESIGN
# -------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

.stApp {
    background: #ffffff;
    color: #202123;
    font-family: 'Inter', sans-serif;
}

/* HIDE STREAMLIT MENU AND TOOLBAR */

#MainMenu {
    display: none !important;
    visibility: hidden !important;
}

[data-testid="stToolbar"] {
    display: none !important;
    visibility: hidden !important;
}

[data-testid="stDecoration"] {
    display: none !important;
}

header[data-testid="stHeader"] {
    display: none !important;
    visibility: hidden !important;
}

footer {
    display: none !important;
    visibility: hidden !important;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #f3f4f6;
    border-right: 1px solid #e5e7eb;
}

section[data-testid="stSidebar"] > div {
    background: #f3f4f6;
}

/* HEADINGS */

h1, h2, h3 {
    color: #202123 !important;
}

/* BUTTONS */

.stButton > button {
    background: #ffffff;
    color: #30343b;
    border: 1px solid #e0e3e8;
    border-radius: 10px;
    padding: 9px 12px;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #eaf2ff;
    border-color: #8bb8f9;
    color: #2563eb;
}

/* CHAT MESSAGES */

[data-testid="stChatMessage"] {
    background: #f8f9fb;
    border: 1px solid #edf0f4;
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 12px;
}

/* CHAT INPUT */

[data-testid="stChatInput"] {
    background: #ffffff;
    border: 1px solid #d9dee7;
    border-radius: 15px;
}

[data-testid="stChatInput"] textarea {
    color: #202123;
}

/* DIVIDERS */

hr {
    border-color: #e5e7eb;
}

</style>
""", unsafe_allow_html=True)


# -------------------------------
# SIDEBAR
# -------------------------------

with st.sidebar:

    st.markdown(
        "<h2 style='color:#2563eb;'>✦ Aurum AI</h2>",
        unsafe_allow_html=True
    )

    st.caption("Your personal AI assistant")

    st.divider()

    st.button(
        "＋ New Chat",
        key="new_chat",
        use_container_width=True,
        on_click=start_new_chat
    )

    if st.session_state.messages:

        if st.button(
            "🗑 Clear Current Chat",
            use_container_width=True
        ):
            db.clear_messages(st.session_state.chat_id)
            start_new_chat()
            st.rerun()

        chat_text = "AURUM AI CONVERSATION\n\n"

        for message in st.session_state.messages:
            chat_text += (
                f"{message['role'].upper()}:\n"
                f"{message['content']}\n\n"
            )

        st.download_button(
            "⬇ Download TXT",
            data=chat_text,
            file_name="Aurum_AI_Conversation.txt",
            mime="text/plain",
            use_container_width=True
        )

        st.download_button(
            "📄 Download PDF",
            data=make_pdf(st.session_state.messages),
            file_name="Aurum_AI_Conversation.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    st.divider()

    st.markdown("### Recent Chats")

    search_query = st.text_input(
        "🔍 Search conversations",
        placeholder="Search chats..."
    )

    if search_query.strip():
        chats = db.search_chats(search_query)
    else:
        chats = db.get_chats()

    if not chats:
        st.caption("No conversations found.")

    for saved_chat_id, title in chats:

        with st.expander(f"💬 {title}"):

            if st.button(
                "Open Chat",
                key=f"open_{saved_chat_id}",
                use_container_width=True
            ):
                load_chat(saved_chat_id)
                st.rerun()

            new_title = st.text_input(
                "Chat name",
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
                    st.warning("Enter a chat name.")

            if st.button(
                "Delete Chat",
                key=f"delete_{saved_chat_id}",
                use_container_width=True
            ):
                db.delete_chat(saved_chat_id)

                if st.session_state.chat_id == saved_chat_id:
                    start_new_chat()

                st.rerun()

    st.divider()

    st.caption("Powered by Groq AI")


# -------------------------------
# WELCOME SCREEN - ONLY LUFFY IMAGE
# -------------------------------

if not st.session_state.messages:

    if IMAGE_PATH.exists():

        left, center, right = st.columns([1, 2, 1])

        with center:
            st.image(
                str(IMAGE_PATH),
                width=300
            )

    else:
        st.warning(
            "Luffy image not found. Please check the images folder."
        )


# -------------------------------
# DISPLAY CHAT HISTORY
# -------------------------------

for index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        # EDIT USER MESSAGE

        if message["role"] == "user":

            with st.expander("✏️ Edit this message"):

                edit_key = (
                    f"edit_text_{st.session_state.chat_id}_"
                    f"{index}_{abs(hash(message['content']))}"
                )

                edited_text = st.text_area(
                    "Edit your message",
                    value=message["content"],
                    key=edit_key
                )

                if st.button(
                    "Save and Regenerate",
                    key=f"edit_button_{index}"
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

                            st.session_state.pending_regenerate = True
                            st.session_state.last_error = None

                            st.rerun()

                        except Exception as error:
                            st.error(f"Edit failed: {error}")

        # REGENERATE LATEST AI RESPONSE

        elif message["role"] == "assistant":

            is_latest = (
                index == len(st.session_state.messages) - 1
            )

            if is_latest:

                if st.button(
                    "🔄 Regenerate Response",
                    key=f"regenerate_{index}"
                ):

                    try:
                        db.delete_last_assistant_message(
                            st.session_state.chat_id
                        )

                        st.session_state.messages.pop()

                        st.session_state.pending_regenerate = True
                        st.session_state.last_error = None

                        st.rerun()

                    except Exception as error:
                        st.error(f"Regeneration failed: {error}")


# -------------------------------
# AUTOMATIC REGENERATION
# -------------------------------

if st.session_state.pending_regenerate:

    st.session_state.pending_regenerate = False

    with st.chat_message("assistant"):

        with st.spinner("Aurum AI is generating a new response..."):

            try:
                generate_response()
                st.session_state.last_error = None

            except Exception as error:

                st.session_state.last_error = str(error)

                st.error(
                    "Aurum AI could not generate a new response. "
                    "Please try again."
                )

    st.rerun()


# -------------------------------
# SHOW ERRORS
# -------------------------------

if st.session_state.last_error:
    st.error(st.session_state.last_error)


# -------------------------------
# CHAT INPUT
# -------------------------------

user_input = st.chat_input("Message Aurum AI...")


if user_input:

    if not user_input.strip():
        st.stop()

    if st.session_state.chat_id is None:
        st.session_state.chat_id = db.create_chat(
            user_input.strip()[:40]
        )

    current_chat_id = st.session_state.chat_id

    user_message = {
        "role": "user",
        "content": user_input.strip()
    }

    st.session_state.messages.append(user_message)

    db.save_message(
        current_chat_id,
        "user",
        user_input.strip()
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        with st.spinner("Aurum AI is thinking..."):

            try:
                generate_response()
                st.session_state.last_error = None

            except Exception as error:

                st.session_state.last_error = str(error)

                st.error(
                    "Aurum AI could not generate a response. "
                    "Please check your connection and try again."
                )

    st.rerun()
