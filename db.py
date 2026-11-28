import sqlite3
import os

DB_FOLDER = "database"
DB_PATH = os.path.join(DB_FOLDER, "chatbot.db")


def get_connection():
    os.makedirs(DB_FOLDER, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_db():
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chat_id) REFERENCES chats(id)
            )
        """)


def create_chat(title="New Chat"):
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO chats (title) VALUES (?)",
            (title,)
        )
        return cursor.lastrowid


def save_message(chat_id, role, content):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO messages (chat_id, role, content)
            VALUES (?, ?, ?)
        """, (chat_id, role, content))


def get_chats():
    with get_connection() as connection:
        return connection.execute("""
            SELECT id, title FROM chats ORDER BY id DESC
        """).fetchall()


def get_messages(chat_id):
    with get_connection() as connection:
        return connection.execute("""
            SELECT role, content
            FROM messages
            WHERE chat_id = ?
            ORDER BY id ASC
        """, (chat_id,)).fetchall()


def rename_chat(chat_id, new_title):
    with get_connection() as connection:
        connection.execute(
            "UPDATE chats SET title = ? WHERE id = ?",
            (new_title, chat_id)
        )


def delete_chat(chat_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM messages WHERE chat_id = ?",
            (chat_id,)
        )
        connection.execute(
            "DELETE FROM chats WHERE id = ?",
            (chat_id,)
        )


def clear_messages(chat_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM messages WHERE chat_id = ?",
            (chat_id,)
        )


def search_chats(search_text):
    search_text = f"%{search_text}%"

    with get_connection() as connection:
        return connection.execute("""
            SELECT DISTINCT chats.id, chats.title
            FROM chats
            LEFT JOIN messages ON chats.id = messages.chat_id
            WHERE chats.title LIKE ? OR messages.content LIKE ?
            ORDER BY chats.id DESC
        """, (search_text, search_text)).fetchall()


def update_message(chat_id, message_index, new_content):
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id FROM messages
            WHERE chat_id = ?
            ORDER BY id ASC
            LIMIT 1 OFFSET ?
        """, (chat_id, message_index))

        result = cursor.fetchone()

        if result is None:
            raise ValueError("Message not found.")

        message_id = result[0]

        cursor.execute("""
            UPDATE messages SET content = ?
            WHERE id = ?
        """, (new_content, message_id))

        cursor.execute("""
            DELETE FROM messages
            WHERE chat_id = ? AND id > ?
        """, (chat_id, message_id))


def delete_last_assistant_message(chat_id):
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id FROM messages
            WHERE chat_id = ? AND role = 'assistant'
            ORDER BY id DESC LIMIT 1
        """, (chat_id,))

        result = cursor.fetchone()

        if result:
            cursor.execute(
                "DELETE FROM messages WHERE id = ?",
                (result[0],)
            )


if __name__ == "__main__":
    initialize_db()
    print("Aurum AI database is ready!")