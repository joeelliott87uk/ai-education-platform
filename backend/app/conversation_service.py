from app.astra import Astra

from app.conversation_repository import (
    create_conversation,
    save_message,
    get_messages,
)


# Process a standard conversation turn
def process_message(
    message,
    mode,
    conversation_id=None,
    project_id=None,
):
    if mode not in ("mentor", "developer"):
        raise ValueError("Invalid working mode.")

    if not message.strip():
        raise ValueError("Message cannot be empty.")

    agent = Astra()

    # Create conversation if required
    if conversation_id is None:
        conversation_id = create_conversation(
            mode,
            project_id,
        )

    # Save learner message
    save_message(
        conversation_id,
        "user",
        message,
        mode,
    )

    # Retrieve conversation history
    messages = [
        {
            "role": item["role"],
            "content": item["content"],
        }
        for item in get_messages(conversation_id)
    ]

    # Generate Astra's response
    response = agent.respond(messages, mode)

    # Save Astra's response
    message_id = save_message(
        conversation_id,
        "assistant",
        response,
        mode,
    )

    return {
        "conversation_id": conversation_id,
        "message_id": message_id,
        "response": response,
        "mode": mode,
    }


# Process a streaming conversation turn
def stream_message(
    message,
    mode,
    conversation_id=None,
    project_id=None,
):
    if mode not in ("mentor", "developer"):
        raise ValueError("Invalid working mode.")

    if not message.strip():
        raise ValueError("Message cannot be empty.")

    agent = Astra()

    # Create conversation if required
    if conversation_id is None:
        conversation_id = create_conversation(
            mode,
            project_id,
        )

    # Save learner message
    save_message(
        conversation_id,
        "user",
        message,
        mode,
    )

    yield {
        "type": "conversation",
        "conversation_id": conversation_id,
    }

    # Retrieve conversation history
    messages = [
        {
            "role": item["role"],
            "content": item["content"],
        }
        for item in get_messages(conversation_id)
    ]

    # Stream Astra's response
    chunks = []

    for chunk in agent.stream(messages, mode):
        chunks.append(chunk)

        yield {
            "type": "delta",
            "content": chunk,
        }

    # Persist complete response
    message_id = save_message(
        conversation_id,
        "assistant",
        "".join(chunks),
        mode,
    )

    yield {
        "type": "complete",
        "message_id": message_id,
    }