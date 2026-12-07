from database import Base, engine, SessionLocal
from config import BOT_TOKEN
from core import start_message_core, switch_active_core
from telebot.types import Message
import telebot

bot = telebot.TeleBot(BOT_TOKEN) # type: ignore
Base.metadata.create_all(engine)

@bot.message_handler(commands=['start']) # type: ignore
def start_message(message: Message):
    with SessionLocal() as session:
        chat = start_message_core(message=message, db=session)

        if not chat:
            bot.send_message(message.chat.id, 'Вы уже зарегистрированы')
        else:
            bot.send_message(message.chat.id, f'Вы успешно зарегистрированы {chat.name}')

@bot.message_handler(commands=['switch']) # type: ignore
def switch_active(message: Message):
    with SessionLocal() as session:
        is_active = switch_active_core(message=message, db=session)

        if is_active is None:
            bot.send_message(message.chat.id, f'Вы не зарегистрированы!')

        elif is_active:
            bot.send_message(message.chat.id, 'Теперь ваши сообщение видят пользователи')
        else:
            bot.send_message(message.chat.id, 'Теперь ваши сообщение не видят пользователи')

if __name__ == "__main__":
    print("bot запущен")
    bot.infinity_polling()  # type: ignore
