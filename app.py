import os
import telebot
import threading
from flask import Flask
from telebot import types

# --- Настройка веб-сервера для Render (чтобы бот не засыпал) ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

# --- Настройка бота ---
# Если вы добавите токен в Render (Environment Variables), он возьмется оттуда.
# Если нет, он возьмет токен, который вписан ниже (замените на свой актуальный).
TOKEN = os.environ.get('TELEGRAM_TOKEN', '9150570945:AAF0OEHZQuxIOVQg-D0u39AFwp9_ABhDEtU')
bot = telebot.TeleBot(TOKEN)

# --- 1. Главное меню ---
@bot.message_handler(commands=['start'])
def start_message(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_buy = types.KeyboardButton('🛒 Покупка') 
    btn_sub = types.KeyboardButton('💎 Подписка')
    btn_snos = types.KeyboardButton('💀 Снос Аккаунта')
    btn_hide = types.KeyboardButton('🔙 Скрыть меню')
    
    markup.add(btn_buy, btn_sub, btn_snos, btn_hide)
    
    bot.send_message(
        message.chat.id, 
        f'Привет, {message.from_user.first_name}! 👋\nВыбери действие в меню ниже:', 
        reply_markup=markup
    )

# --- 2. Раздел "Подписка" ---
@bot.message_handler(func=lambda message: message.text == '💎 Подписка')
def subscription_message(message):
    markup = types.InlineKeyboardMarkup()
    contact_button = types.InlineKeyboardButton(text='💳 Оформить подписку', url='https://t.me/Happysnose')
    markup.add(contact_button)
    
    text = (
        '💎 **ДОСТУПНЫЕ ТАРИФЫ ПОДПИСКИ**\n'
        '━━━━━━━━━━━━━━━━━━━━\n\n'
        '📅 **7 дней — 350 ₽**\n'
        '├ Запросов: 7 в день\n'
        '└ Для быстрых задач\n\n'
        '📅 **30 дней — 1200 ₽**\n'
        '├ Запросов: 12 в день\n'
        '└ Выгоднее на 40%\n\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        '👇 Нажмите кнопку ниже, чтобы оплатить и получить доступ:'
    )
    
    bot.send_message(message.chat.id, text, reply_markup=markup, parse_mode='Markdown')

# --- 3. Раздел "Покупка" ---
@bot.message_handler(func=lambda message: message.text == '🛒 Покупка')
def buy_message(message):
    markup = types.InlineKeyboardMarkup()
    contact_button = types.InlineKeyboardButton(text='✍️ Написать продавцу', url='https://t.me/Happysnose')
    markup.add(contact_button)
    
    try:
        # Бот попытается отправить картинку logo.jpg (если она загружена на GitHub)
        with open('logo.jpg', 'rb') as photo:
            bot.send_photo(
                message.chat.id, 
                photo, 
                caption='Добро пожаловать в **LunacyBreaker**! Следите за актуальными зеркалами. Скидки активны.\n\nПо вопросам покупки: 👉 @Happysnose', 
                parse_mode='Markdown',
                reply_markup=markup
            )
    except FileNotFoundError:
        # Если картинки нет, отправит просто текст
        bot.send_message(
            message.chat.id, 
            '🛒 По вопросам покупки писать в лс:\n👉 @Happysnose', 
            reply_markup=markup
        )

# --- 4. Раздел "Снос Аккаунта" ---
@bot.message_handler(func=lambda message: message.text == '💀 Снос Аккаунта')
def snos_message(message):
    bot.send_message(
        message.chat.id, 
        '💀 **Снос аккаунтов**\n\nКиньте юзернейм кого хотите снести:\n\n**Пример:** @user8338', 
        parse_mode='Markdown'
    )

# --- 5. Кнопка "Скрыть меню" ---
@bot.message_handler(func=lambda message: message.text == '🔙 Скрыть меню')
def hide_menu(message):
    markup = types.ReplyKeyboardRemove()
    bot.send_message(message.chat.id, 'Меню скрыто. Чтобы вернуть — напиши /start', reply_markup=markup)

# --- 6. Проверка юзернейма (если нет подписки) ---
@bot.message_handler(func=lambda message: message.text.startswith('@'))
def check_username(message):
    markup = types.InlineKeyboardMarkup()
    buy_button = types.InlineKeyboardButton(text='💎 Купить подписку', url='https://t.me/Happysnose')
    markup.add(buy_button)
    
    bot.send_message(
        message.chat.id,
        '❌ **У вас нету подписки.**\n\nЕё вы можете купить в разделе **«💎 Подписка»**.\nНажмите кнопку ниже, чтобы перейти к оформлению.',
        reply_markup=markup,
        parse_mode='Markdown'
    )

# --- 7. Эхо (ответ на любой другой текст) ---
@bot.message_handler(content_types=['text'])
def echo_message(message):
    bot.send_message(message.chat.id, f'Ты написал: {message.text}\n(А лучше нажми на кнопку в меню!)')

# --- Запуск ---
if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    print("Бот запущен и ждет сообщений...")
    bot.infinity_polling()
