import telebot
from telebot import types
import sqlite3
import brawlstats
import time

bot = telebot.TeleBot('8456672381:AAGRphBlwwS1uhHIep8MHGTcHiDsy2uwSsw')
client = brawlstats.Client("eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiIsImtpZCI6IjI4YTMxOGY3LTAwMDAtYTFlYi03ZmExLTJjNzQzM2M2Y2NhNSJ9.eyJpc3MiOiJzdXBlcmNlbGwiLCJhdWQiOiJzdXBlcmNlbGw6Z2FtZWFwaSIsImp0aSI6IjI1YjQ1ZTU2LWFiOGMtNGNkOS1iMzFmLTZhY2Q5YWU2Y2QzNyIsImlhdCI6MTc4MDMyOTY5OCwic3ViIjoiZGV2ZWxvcGVyLzU2NmNlMDE3LTY0ZjAtZjRlZC04ODk1LWFlZDlhMDFkOGZlZiIsInNjb3BlcyI6WyJicmF3bHN0YXJzIl0sImxpbWl0cyI6W3sidGllciI6ImRldmVsb3Blci9zaWx2ZXIiLCJ0eXBlIjoidGhyb3R0bGluZyJ9LHsiY2lkcnMiOlsiNS4yNTMuNjYuMTMiXSwidHlwZSI6ImNsaWVudCJ9XX0.hiPgaNJGz3qffWFAAFN7Bhu0g8BEWQWNOG6fLByoqH7jb5LOntlQOFoooBgGncCJC6sGQQYG5i2H4un2Rit57g", syns = True)


connection = sqlite3.connect('brawl_stars_database.db', check_same_thread=False)
cursor = connection.cursor()

cursor.execute(''' 
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY, 
    tag TEXT, 
    trophies INTEGER, 
    username TEXT,
    ts INTEGER DEFAULT 0,
    rating INTEGER DEFAULT 0,
    last_teammate_id INTEGER DEFAULT NULL,
    ban_until INTEGER DEFAULT NULL
) ''')
connection.commit()

last_teammate = {}

@bot.message_handler(commands=['start']) 
def basa(message):  
    cursor.execute("SELECT tag FROM users WHERE id = ?", (message.chat.id,))
    data = cursor.fetchone()

    markup = types.InlineKeyboardMarkup()
    if data is None:
        btn1 = types.InlineKeyboardButton("Просмотреть все функции", callback_data="prosm")
        btn2 = types.InlineKeyboardButton("Регистрация", callback_data="reg")
        markup.add(btn1, btn2)
        bot.send_message(message.chat.id, "Добро пожаловать в бот по бравл старсу! Чтобы продолжить, нужно зарегистрироваться.", reply_markup=markup)
    else:
        user_tag = data[0]
        try:
            player = client.get_player(user_tag)
            cursor.execute("UPDATE users SET trophies = ? WHERE id = ?", (player.trophies, message.chat.id))
            connection.commit()
        except Exception as e:
            bot.send_message(message.chat.id, f"Ошибка при получении данных игрока: {e}")
            return

        btn3 = types.InlineKeyboardButton("Просмотреть все функции", callback_data="prosm")
        btn4 = types.InlineKeyboardButton("Просмотреть мету(май 2026)", callback_data="meta")
        btn5 = types.InlineKeyboardButton("Поиск команды(beta)", callback_data="team")
        markup.add(btn3, btn4)
        markup.add(btn5)
        bot.send_message(message.chat.id, f"Добро пожаловать обратно! {player.name}", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def ddpp(call):
    markup = types.InlineKeyboardMarkup()
    bot.answer_callback_query(call.id)
    
    if call.data == "prosm":
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        vern_btn = types.InlineKeyboardButton("вернуться", callback_data="vern")
        markup.add(vern_btn)
        bot.send_message(call.message.chat.id, "список будущих функций(indev) \n 1) поиск команды - выполнено! \n 2) поиск клуба \n 3) нынешняя мета(май 2026) - выполнено! \n 4) пики на карты", reply_markup=markup)
    
    elif call.data == "reg":
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        vern_btn = types.InlineKeyboardButton("вернуться", callback_data="vern")
        markup.add(vern_btn)
        reg = bot.send_message(call.message.chat.id, "Введите ваш внутриигровой тег бравлс старса")
        bot.register_next_step_handler(reg, save_tag)  
    
    elif call.data == "meta":
        vern_btn = types.InlineKeyboardButton("вернуться", callback_data="vern")
        markup.add(vern_btn)
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        try:
            bot.send_photo(call.message.chat.id, open("meta.jpg", 'rb'), reply_markup=markup)
        except Exception as e:
            bot.send_message(call.message.chat.id, f"Ошибка загрузки изображения: {e}", reply_markup=markup)
    
    elif call.data == "team":
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        user_id = call.message.chat.id
        
        # Проверка бана
        cursor.execute("SELECT ban_until FROM users WHERE id = ?", (user_id,))
        ban_data = cursor.fetchone()
        if ban_data and ban_data[0] and int(time.time()) < ban_data[0]:
            remaining = (ban_data[0] - int(time.time()))
            vern_btn = types.InlineKeyboardButton("вернуться", callback_data="vern")
            markup.add(vern_btn)
            bot.send_message(user_id, f"Вы заблокированы в поиске команды. Бан истекает через {remaining} сек.", reply_markup=markup)
            return

        cursor.execute("SELECT tag, trophies, username FROM users WHERE id = ?", (user_id,))
        user_data = cursor.fetchone()
        
        if user_data is None:
            vern_btn = types.InlineKeyboardButton("вернуться", callback_data="vern")
            markup.add(vern_btn)
            bot.send_message(user_id, "Вы не зарегистрированы! Пожалуйста, пройдите регистрацию.", reply_markup=markup)
            return

        user_tag, user_trophies, user_name = user_data
        
        cursor.execute("UPDATE users SET ts = 1 WHERE id = ?", (user_id,))
        connection.commit()

        cursor.execute('''
            SELECT id, tag, username, trophies FROM users 
            WHERE ts = 1 AND id != ? AND ABS(trophies - ?) <= 300000 
            LIMIT 1
        ''', (user_id, user_trophies))
        teammate = cursor.fetchone()
        
        if teammate:
            teammate_id, teammate_tag, teammate_name, teammate_trophies = teammate
            
            cursor.execute("UPDATE users SET ts = 0 WHERE id IN (?, ?)", (user_id, teammate_id))

            # Сохраняем напарника в БД и словаре
            cursor.execute("UPDATE users SET last_teammate_id = ? WHERE id = ?", (teammate_id, user_id))
            cursor.execute("UPDATE users SET last_teammate_id = ? WHERE id = ?", (user_id, teammate_id))
            connection.commit()

            last_teammate[user_id] = teammate_id
            last_teammate[teammate_id] = user_id

            vern_btn = types.InlineKeyboardButton("В меню", callback_data="vern")
            rep_btn = types.InlineKeyboardButton("Пожаловаться на игрока", callback_data="rep")
            markup.add(vern_btn, rep_btn)

            msg_to_user = (
                f"Напарник найден!\n"
                f"Имя: {teammate_name}\n"
                f"Тег: <code>{teammate_tag}</code>\n"
                f"Кубки игрока: {teammate_trophies}\n"
                f"Добавьте его в игре по тегу."
            )
            bot.send_message(user_id, msg_to_user, reply_markup=markup, parse_mode="HTML")

            msg_to_teammate = (
                f"Напарник найден!\n"
                f"Имя: {user_name}\n"
                f"Тег: <code>{user_tag}</code>\n"
                f"Кубки игрока: {user_trophies}\n"
                f"Добавьте его в игре по тегу."
            )
            bot.send_message(teammate_id, msg_to_teammate, reply_markup=markup, parse_mode="HTML")

        else:
            cancel_btn = types.InlineKeyboardButton("Отменить поиск", callback_data="cancel_search")
            markup.add(cancel_btn)
            bot.send_message(user_id, f"Вы встали в очередь поиска команды. Ваши кубки: {user_trophies}.\nЖдем подходящего игрока...", reply_markup=markup)

    elif call.data == "cancel_search":
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        cursor.execute("UPDATE users SET ts = 0 WHERE id = ?", (call.message.chat.id,))
        connection.commit()
        vern_btn = types.InlineKeyboardButton("вернуться", callback_data="vern")
        markup.add(vern_btn)
        bot.send_message(call.message.chat.id, "Поиск команды отменен.", reply_markup=markup)

    elif call.data == "rep":
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        markup4 = types.InlineKeyboardMarkup()
        rep_btn1 = types.InlineKeyboardButton("Неверные данные / не принимает в друзья", callback_data="lie")
        rep_btn2 = types.InlineKeyboardButton("Игрок ужасно отыграл", callback_data="bad")
        markup4.add(rep_btn1, rep_btn2)
        bot.send_message(call.message.chat.id, "На что вы хотите пожаловаться?", reply_markup=markup4)

    elif call.data == "lie":
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        user_id = call.message.chat.id

        # Берём ID напарника — сначала из словаря, потом из БД
        reported_id = last_teammate.get(user_id)
        if not reported_id:
            cursor.execute("SELECT last_teammate_id FROM users WHERE id = ?", (user_id,))
            result = cursor.fetchone()
            reported_id = result[0] if result else None

        if reported_id:
            cursor.execute("UPDATE users SET rating = rating - 2 WHERE id = ?", (reported_id,))
            connection.commit()

            # Проверка порога бана
            cursor.execute("SELECT rating FROM users WHERE id = ?", (reported_id,))
            rating_data = cursor.fetchone()
            if rating_data and rating_data[0] <= -1:
                ban_until = int(time.time()) + 30
                cursor.execute("UPDATE users SET ban_until = ? WHERE id = ?", (ban_until, reported_id))
                connection.commit()
                try:
                    bot.send_message(reported_id, "Вы заблокированы в поиске команды на 30 секунд из-за жалоб.")
                except:
                    pass

        vern_btn = types.InlineKeyboardButton("вернуться", callback_data="vern")
        markup.add(vern_btn)
        bot.send_message(call.message.chat.id, "Жалоба успешно отправлена.", reply_markup=markup)

    elif call.data == "bad":
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        user_id = call.message.chat.id

        reported_id = last_teammate.get(user_id)
        if not reported_id:
            cursor.execute("SELECT last_teammate_id FROM users WHERE id = ?", (user_id,))
            result = cursor.fetchone()
            reported_id = result[0] if result else None

        if reported_id:
            cursor.execute("UPDATE users SET rating = rating - 1 WHERE id = ?", (reported_id,))
            connection.commit()

            cursor.execute("SELECT rating FROM users WHERE id = ?", (reported_id,))
            rating_data = cursor.fetchone()
            if rating_data and rating_data[0] <= -1:
                ban_until = int(time.time()) + 30
                cursor.execute("UPDATE users SET ban_until = ? WHERE id = ?", (ban_until, reported_id))
                connection.commit()
                try:
                    bot.send_message(reported_id, "Вы заблокированы в поиске команды на 30 секунд из-за жалоб.")
                except:
                    pass

        vern_btn = types.InlineKeyboardButton("вернуться", callback_data="vern")
        markup.add(vern_btn)
        bot.send_message(call.message.chat.id, "Жалоба успешно отправлена.", reply_markup=markup)

    elif call.data == "vern":
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        basa(call.message)

def save_tag(message):
    user_tag = message.text
    user_id = message.chat.id
    try:
        player = client.get_player(user_tag)
        player_troph = player.trophies
        player_name = player.name

        cursor.execute("INSERT OR REPLACE INTO users (id, tag, trophies, username, ts) VALUES (?, ?, ?, ?, 0)", (user_id, user_tag, player_troph, player_name))
        connection.commit()
        markup2 = types.InlineKeyboardMarkup()
        vern2_btn = types.InlineKeyboardButton("В меню", callback_data="vern")
        markup2.add(vern2_btn)
        bot.send_message(message.chat.id, f"Успех! Игрок {player_name} зарегистрирован", reply_markup=markup2)
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка при регистрации: {e}")

bot.infinity_polling()