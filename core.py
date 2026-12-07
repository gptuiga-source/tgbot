from telebot.types import Message
from sqlalchemy.orm import Session
from sqlalchemy import select
from models import Chat



def start_message_core(message: Message, db: Session) -> Chat | None:

    chat_id = message.chat.id

    if db.scalar(select(Chat).where(Chat.chat_id==chat_id)):
        return None


    if message.from_user is not None:
        name = message.from_user.first_name
    else:
        name = "Неизвестный"



    chat = Chat(chat_id=chat_id, name=name)

    db.add(chat)
    db.commit()
    db.refresh(chat)

    return chat

def switch_active_core(message: Message, db: Session) -> bool | None:
    chat_id = message.chat.id
    chat = db.scalar(select(Chat).where(Chat.chat_id == chat_id))

    if not chat:
        return None

    chat.is_active = not chat.is_active

    db.commit()

    return chat.is_active