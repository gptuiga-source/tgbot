from telebot.types import Message
from sqlalchemy.orm import Session
from sqlalchemy import select
from models import Chat



def start_message_core(message: Message, db: Session) -> Chat:
    chat = get_registered_user_core(message=message, db=db)

    if chat:
        return chat

    name = message.from_user.first_name if message.from_user else "Аноним"
    chat = Chat(chat_id=message.chat.id, name=name)

    db.add(chat)
    db.commit()
    db.refresh(chat)

    return chat


def switch_active_core(message: Message, db: Session) -> bool | None:
    chat = get_registered_user_core(message=message, db=db)

    if not chat:
        return None

    chat.is_active = not chat.is_active

    db.commit()

    return chat.is_active

def broadcast_message_core(message: Message, db: Session) -> list[int] | bool | None:
    chat = get_registered_user_core(message=message, db=db)

    if not chat: # если исполнитель не найден
        return None

    if not chat.is_active: # если is_active = False
        return False

    # Собирает список всех chat_id пользователей у которых is_active=True и кроме текущего
    chats = db.scalars(select(Chat.chat_id).where(Chat.chat_id != chat.chat_id, Chat.is_active==True)).all()
    return list(chats)

    
def get_registered_user_core(message: Message, db: Session) -> Chat | None:
    query = select(Chat).where(Chat.chat_id == message.chat.id)
    chat = db.scalar(query)

    if chat:
        return chat
    
    return None 


def delete_user_core(chat_id: int, db: Session) -> None:
    query = select(Chat).where(Chat.chat_id == chat_id)
    chat_user = db.scalar(query)

    if chat_user:
        db.delete(chat_user)
        db.commit()