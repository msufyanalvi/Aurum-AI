
import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# Get API key from Streamlit Cloud Secrets or local .env
try:
    api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found. Add it to your local .env "
        "file or Streamlit Cloud Secrets."
    )

client = Groq(api_key=api_key)

MODEL = "openai/gpt-oss-120b"

SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are Aurum AI, a helpful, friendly and intelligent "
        "AI assistant. Give clear, accurate and useful answers. "
        "Use simple language when appropriate."
    )
}


def prepare_messages(messages):
    clean_messages = [SYSTEM_MESSAGE]

    for message in messages:
        if not isinstance(message, dict):
            continue

        role = message.get("role")
        content = message.get("content")

        if role not in ["user", "assistant"]:
            continue

        if not isinstance(content, str) or not content.strip():
            continue

        clean_messages.append({
            "role": role,
            "content": content
        })

    if len(clean_messages) == 1:
        raise ValueError("Please enter a message.")

    return clean_messages


def stream_chat_with_ai(messages):
    clean_messages = prepare_messages(messages)

    stream = client.chat.completions.create(
        model=MODEL,
        messages=clean_messages,
        max_completion_tokens=1500,
        stream=True
    )

    for chunk in stream:
        if not chunk.choices:
            continue

        content = chunk.choices[0].delta.content

        if content:
            yield content


def chat_with_ai(messages):
    return "".join(stream_chat_with_ai(messages))


if __name__ == "__main__":
    print("==============================")
    print("          AURUM AI")
    print("==============================")
    print("Type 'exit' to stop.\n")

    history = []

    while True:
        user_message = input("You: ").strip()

        if user_message.lower() == "exit":
            print("Chatbot closed.")
            break

        if not user_message:
            continue

        history.append({
            "role": "user",
            "content": user_message
        })

        try:
            print("\nAurum AI: ", end="", flush=True)

            reply_parts = []

            for part in stream_chat_with_ai(history):
                print(part, end="", flush=True)
                reply_parts.append(part)

            reply = "".join(reply_parts)

            history.append({
                "role": "assistant",
                "content": reply
            })

            print("\n")

        except Exception as error:
            history.pop()
            print("\nError:", error)
