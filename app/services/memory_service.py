# In-memory conversation store
conversation_history = []


def add_message(role: str, content: str):
    """
    Store a conversation message.
    """
    conversation_history.append(
        {
            "role": role,
            "content": content,
        }
    )


def get_history(limit: int = 6):
    """
    Return the latest conversation messages.
    """
    return conversation_history[-limit:]


def clear_history():
    """
    Clear all stored messages.
    """
    conversation_history.clear()