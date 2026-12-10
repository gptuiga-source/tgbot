from database import Base, engine, SessionLocal
from config import BOT_TOKEN
from core import start_message_core, switch_active_core, broadcast_message_core, get_registered_user_core, delete_user_core
from telebot.types import Message, BotCommand
from telebot.apihelper import ApiTelegramException
import telebot
import time

bot = telebot.TeleBot(BOT_TOKEN) # type: ignore
Base.metadata.create_all(engine)

@bot.message_handler(commands=['start'])  # type: ignore
def start_message(message: Message) -> None:
    with SessionLocal() as session:
        existing_chat = get_registered_user_core(message=message, db=session)

        if existing_chat:
            bot.send_message(message.chat.id, f'Вы уже зарегистрированы, {existing_chat.name}!')
            return

        chat = start_message_core(message=message, db=session)
        bot.send_message(message.chat.id, f'Вы успешно зарегистрированы, {chat.name}!')
        bot.send_message(message.chat.id, f'Ваш статус сейчас не активен — ваши сообщения никто не видит.\n'
                    'Чтобы это исправить, нажмите /switch')
        return

@bot.message_handler(commands=['switch']) # type: ignore
def switch_active(message: Message):
    with SessionLocal() as session:
        chat = get_registered_user_core(message=message, db=session)

        if chat is None:
            bot.reply_to(message, 'Вы не зарегистрированы!') #type: ignore 
            return 

        if not chat.is_active:
            switch_active_core(message=message, db=session)
            bot.send_message(
                message.chat.id, 
                'Теперь ваши сообщения видят другие пользователи.\n'
                'Чтобы скрыть их снова, нажмите /switch'
            )            
            return 

        switch_active_core(message=message, db=session)
        bot.send_message(
            message.chat.id, 
            'Теперь никто не видит ваши сообщения.\n'
            'Чтобы это исправить, нажмите на /switch'
        )
        return 

@bot.message_handler(func=lambda message: True)  #type: ignore
def broadcast_message(message: Message):
    with SessionLocal() as session:
        chat = get_registered_user_core(message=message, db=session)
        chats_id = broadcast_message_core(message=message, db=session)

        if not chat:
            bot.reply_to(message, 'Вы не зарегистрированы!') #type: ignore 
            return    

        if not chat.is_active:
            bot.reply_to(message, 'У вас выключена рассылка!') #type: ignore 
            return 

        if isinstance(chats_id, list):
            for chat_id in chats_id:


                try:
                    bot.send_message(chat_id, f'{chat.name}: {message.text}')
                    time.sleep(0.05)
                except ApiTelegramException as e:
                    if e.error_code in (403, 400): #type: ignore
                        delete_user_core(chat_id=chat_id, db=session)
                    else:
                        pass 

if __name__ == "__main__":
    bot.set_my_commands([
        BotCommand("start", "Регистрация и проверка статуса"),
        BotCommand("switch", "Включить или выключить видимость сообщений")
    ])

    print("bot запущен")
    bot.infinity_polling()  # type: ignore
