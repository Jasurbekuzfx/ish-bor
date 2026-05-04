import telebot
from telebot import types
import os

# 1. ASOSIY SOZLAMALAR
API_TOKEN = '8370546565:AAHeTmhddLLNRCNGgEkXFWaXrP6EELj5Mo8'
CHANNEL_ID = '@kunlik_ishlarborku' 
ADMIN_ID = 8225823974 

# Papkadagi rasm nomi (main.py bilan bir papkada bo'lishi shart)
LOGO_FILE = "1777873386466.jpg" 

bot = telebot.TeleBot(API_TOKEN)
user_data = {}

# Majburiy obunani tekshirish funksiyasi
def check_sub(user_id):
    try:
        status = bot.get_chat_member(CHANNEL_ID, user_id).status
        return status in ['creator', 'administrator', 'member']
    except Exception as e:
        print(f"Obuna tekshirishda xato: {e}")
        return False

@bot.message_handler(commands=['start'])
def start(message):
    if check_sub(message.from_user.id):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add("🏢 Ish beruvchi", "🔍 Ish qidiruvchi")
        bot.send_message(message.chat.id, "Xush kelibsiz! Bo'limni tanlang:", reply_markup=markup)
    else:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("Kanalga a'zo bo'lish", url=f"https://t.me/{CHANNEL_ID[1:]}"))
        markup.add(types.InlineKeyboardButton("✅ Tekshirish", callback_data="check_subscription"))
        bot.send_message(message.chat.id, f"Botdan foydalanish uchun {CHANNEL_ID} kanaliga a'zo bo'lishingiz kerak!", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "check_subscription")
def check_callback(call):
    if check_sub(call.from_user.id):
        bot.answer_callback_query(call.id, "Rahmat! Obuna tasdiqlandi.")
        bot.delete_message(call.message.chat.id, call.message.message_id)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add("🏢 Ish beruvchi", "🔍 Ish qidiruvchi")
        bot.send_message(call.message.chat.id, "Endi foydalanishingiz mumkin. Bo'limni tanlang:", reply_markup=markup)
    else:
        bot.answer_callback_query(call.id, "Siz hali ham kanalga a'zo emassiz! ❌", show_alert=True)

@bot.message_handler(func=lambda message: message.text == "🔍 Ish qidiruvchi")
def search_job(message):
    bot.send_message(message.chat.id, f"Barcha e'lonlar kanalimizda: {CHANNEL_ID}")

@bot.message_handler(func=lambda message: message.text == "🏢 Ish beruvchi")
def post_job(message):
    if not check_sub(message.from_user.id):
        return start(message)
    user_data[message.chat.id] = {}
    msg = bot.send_message(message.chat.id, "🛠 1. Ish nomini kiriting:", reply_markup=types.ReplyKeyboardRemove())
    bot.register_next_step_handler(msg, get_job_name)

def get_job_name(message):
    user_data[message.chat.id]['name'] = message.text
    msg = bot.send_message(message.chat.id, "📝 2. Ish tavsifini yozing:")
    bot.register_next_step_handler(msg, get_job_desc)

def get_job_desc(message):
    user_data[message.chat.id]['desc'] = message.text
    msg = bot.send_message(message.chat.id, "💰 3. Ish haqini kiriting:")
    bot.register_next_step_handler(msg, get_job_price)

def get_job_price(message):
    user_data[message.chat.id]['price'] = message.text
    msg = bot.send_message(message.chat.id, "📍 4. Manzilni kiriting:")
    bot.register_next_step_handler(msg, get_job_loc)

def get_job_loc(message):
    user_data[message.chat.id]['location'] = message.text
    msg = bot.send_message(message.chat.id, "📞 5. Telefon raqamingiz:")
    bot.register_next_step_handler(msg, get_job_phone)

def get_job_phone(message):
    user_data[message.chat.id]['phone'] = message.text
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add("🖼 Rasm yo'q")
    msg = bot.send_message(message.chat.id, "📸 6. Rasm yuboring yoki tugmani bosing:", reply_markup=markup)
    bot.register_next_step_handler(msg, admin_approval)

def admin_approval(message):
    chat_id = message.chat.id
    data = user_data[chat_id]
    
    post_text = (
        f"📢 *YANGI E'LON:*\n\n"
        f"🛠 *Ish:* {data['name']}\n"
        f"📝 *Tavsif:* {data['desc']}\n"
        f"💰 *Narxi:* {data['price']}\n"
        f"📍 *Manzil:* {data['location']}\n"
        f"📞 *Aloqa:* {data['phone']}\n"
        f"👤 *Yuboruvchi:* @{message.from_user.username if message.from_user.username else 'User'}"
    )

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"ok_{chat_id}"),
               types.InlineKeyboardButton("❌ Rad etish", callback_data=f"no_{chat_id}"))

    bot.send_message(chat_id, "✅ E'lon adminga yuborildi.")

    if message.content_type == 'photo':
        bot.send_photo(ADMIN_ID, message.photo[-1].file_id, caption=post_text, reply_markup=markup, parse_mode="Markdown")
    else:
        if os.path.exists(LOGO_FILE):
            with open(LOGO_FILE, 'rb') as photo:
                bot.send_photo(ADMIN_ID, photo, caption=post_text, reply_markup=markup, parse_mode="Markdown")
        else:
            bot.send_message(ADMIN_ID, post_text, reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data.startswith(("ok", "no")))
def handle_admin(call):
    user_id = int(call.data.split('_')[1])
    if call.data.startswith("ok"):
        try:
            # E'lon ostiga botga o'tish tugmasi
            markup = types.InlineKeyboardMarkup()
            bot_username = bot.get_me().username
            markup.add(types.InlineKeyboardButton("➕ E'lon berish", url=f"https://t.me/{bot_username}"))

            if call.message.content_type == 'photo':
                bot.send_photo(CHANNEL_ID, call.message.photo[-1].file_id, caption=call.message.caption, parse_mode="Markdown", reply_markup=markup)
            else:
                bot.send_message(CHANNEL_ID, call.message.text, parse_mode="Markdown", reply_markup=markup)
            
            bot.send_message(user_id, "🎉 E'lon kanalda chop etildi.")
            bot.delete_message(ADMIN_ID, call.message.message_id)
        except Exception as e:
            bot.send_message(ADMIN_ID, f"Kanal xatosi: {e}")
    elif call.data.startswith("no"):
        bot.send_message(user_id, "❌ E'lon rad etildi.")
        bot.delete_message(ADMIN_ID, call.message.message_id)

bot.polling(none_stop=True)