
from datetime import datetime

from app.models.conversation import Conversation
from app.models.conversation_message import ConversationMessage


def create_conversation(db, user_id):
    conversation = Conversation(user_id=user_id)

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def get_conversation(db, conversation_id, user_id):
    return (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        .first()
    )


def save_message(db, conversation_id, role, content):
    message = ConversationMessage(
        conversation_id=conversation_id,
        role=role,
        content=content
    )

    db.add(message)

    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()

    if conversation:
        conversation.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(message)

    return message


def get_conversation_history(db, conversation_id, limit=10):
    messages = (
        db.query(ConversationMessage)
        .filter(
            ConversationMessage.conversation_id == conversation_id
        )
        .order_by(ConversationMessage.created_at.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "role": message.role,
            "content": message.content
        }
        for message in reversed(messages)
    ]
