from app.database import get_connection


# Create a new conversation
def create_conversation(mode, project_id=None):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO conversations (project_id, mode)
            VALUES (%s, %s)
            """,
            (project_id, mode),
        )

        conversation_id = cursor.lastrowid
        connection.commit()

        return conversation_id

    finally:
        cursor.close()
        connection.close()


# Save a message and update conversation state
def save_message(conversation_id, role, content, mode):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO messages
                (conversation_id, role, content, mode)
            VALUES (%s, %s, %s, %s)
            """,
            (conversation_id, role, content, mode),
        )

        message_id = cursor.lastrowid

        cursor.execute(
            """
            UPDATE conversations
            SET mode = %s, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            """,
            (mode, conversation_id),
        )

        connection.commit()

        return message_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Retrieve conversation history
def get_messages(conversation_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, role, content, mode, created_at
            FROM messages
            WHERE conversation_id = %s
            ORDER BY id ASC
            """,
            (conversation_id,),
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()