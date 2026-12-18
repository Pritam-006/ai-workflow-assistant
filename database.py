
import os

import psycopg
from dotenv import load_dotenv
from uuid import UUID
from psycopg.types.json import Jsonb

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured.")

    return psycopg.connect(DATABASE_URL)


def test_database_connection():
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT version();")
                result = cursor.fetchone()

                print("PostgreSQL connection successful!")
                print(result[0])

    except psycopg.Error as error:
        print("Database connection failed:", error)

def create_tables():
    with get_connection() as connection:
        with connection.cursor() as cursor:

            # Create conversations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id UUID PRIMARY KEY,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # Create messages table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id BIGSERIAL PRIMARY KEY,

                    conversation_id UUID NOT NULL,

                    role TEXT NOT NULL,

                    content TEXT,

                    message_data JSONB NOT NULL,

                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

                    CONSTRAINT fk_conversation
                        FOREIGN KEY (conversation_id)
                        REFERENCES conversations(id)
                        ON DELETE CASCADE
                );
            """)

            # Index for faster conversation history lookup
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_messages_conversation_id
                ON messages(conversation_id);
            """)

        connection.commit()

    print("Database tables created successfully!")


if __name__ == "__main__":
    test_database_connection()
    create_tables()


def create_conversation(conversation_id: UUID):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO conversations (id)
                VALUES (%s)
                ON CONFLICT (id) DO NOTHING;
                """,
                (conversation_id,)
            )


def get_conversation_history(conversation_id: UUID):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT message_data
                FROM messages
                WHERE conversation_id = %s
                ORDER BY id ASC;
                """,
                (conversation_id,)
            )

            rows = cursor.fetchall()

            return [row[0] for row in rows]


def save_messages(conversation_id: UUID, messages: list):
    with get_connection() as connection:
        with connection.cursor() as cursor:

            for message in messages:
                cursor.execute(
                    """
                    INSERT INTO messages (
                        conversation_id,
                        role,
                        content,
                        message_data
                    )
                    VALUES (%s, %s, %s, %s);
                    """,
                    (
                        conversation_id,
                        message.get("role", "unknown"),
                        message.get("content", ""),
                        Jsonb(message)
                    )
                )


def list_conversations():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    c.id,
                    c.created_at,
                    first_message.content AS title,
                    last_message.created_at AS updated_at
                FROM conversations c

                LEFT JOIN LATERAL (
                    SELECT content
                    FROM messages
                    WHERE conversation_id = c.id
                    AND role = 'user'
                    ORDER BY id ASC
                    LIMIT 1
                ) first_message ON TRUE

                LEFT JOIN LATERAL (
                    SELECT created_at
                    FROM messages
                    WHERE conversation_id = c.id
                    ORDER BY id DESC
                    LIMIT 1
                ) last_message ON TRUE

                ORDER BY
                    COALESCE(last_message.created_at, c.created_at) DESC;
            """)

            rows = cursor.fetchall()

            conversations = []

            for row in rows:
                conversations.append({
                    "id": str(row[0]),
                    "created_at": row[1].isoformat() if row[1] else None,
                    "title": row[2] or "New conversation",
                    "updated_at": row[3].isoformat() if row[3] else None
                })

            return conversations


def delete_conversation(conversation_id: UUID):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM conversations
                WHERE id = %s
                RETURNING id;
                """,
                (conversation_id,)
            )

            deleted = cursor.fetchone()

            return deleted is not None

