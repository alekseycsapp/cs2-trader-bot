import telebot
from telebot import types
import sqlite3
import json
from datetime import datetime, timedelta
import csv
import os
import random
import string
import threading
import time
import io
import re
import telebot
from telebot import types
import sqlite3
import json
from datetime import datetime, timedelta
import csv
import os
import random
import string
import threading
import time
import io
import re

# ==================== КОНФИГУРАЦИЯ ====================
TOKEN = "8943340622:AAEya3H_fcqIrdEBV84qNXcKsS-U75XguYw"
OWNER_ID = 1643532283  # Ваш Telegram ID

bot = telebot.TeleBot(TOKEN)


# ==================== БАЗА СКИНОВ ====================  <-- ВСТАВЛЯЙТЕ СЮДА
def load_skins_db():
    """Загрузка базы скинов из JSON"""
    try:
        with open('skins_db.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

            # Это словарь, где ключи — названия скинов
            if isinstance(data, dict):
                # Проверяем, что ключи — это названия скинов
                keys = list(data.keys())
                if keys and isinstance(keys[0], str):
                    print(f"✅ Загружено {len(data)} скинов (ключи — названия)")
                    # Преобразуем в список для удобства поиска
                    return [{'name': key, **value} for key, value in data.items()]

            # Если это список
            elif isinstance(data, list):
                print(f"✅ Загружено {len(data)} скинов (список)")
                return data

            print("❌ Неизвестный формат данных")
            return []

    except FileNotFoundError:
        print("❌ Файл skins_db.json не найден!")
        return []
    except json.JSONDecodeError as e:
        print(f"❌ Ошибка в файле skins_db.json: {e}")
        return []


# Загружаем базу при старте
SKINS_DB = load_skins_db()
print(f"✅ Загружено {len(SKINS_DB)} скинов")
print(f"Тип данных: {type(SKINS_DB)}")
if SKINS_DB:
    print(f"Первый элемент: {SKINS_DB[0].keys() if isinstance(SKINS_DB[0], dict) else SKINS_DB[0]}")


def search_skins(query):
    """Поиск скинов по названию (автодополнение)"""
    if not SKINS_DB:
        return []

    results = []
    query_lower = query.lower()

    for skin in SKINS_DB:
        name = skin.get('name', '') or skin.get('market_hash_name', '')
        if query_lower in name.lower():
            results.append(name)
            if len(results) >= 10:
                break
    return results


# ==================== БАЗА ДАННЫХ ====================
def init_db():
    """Инициализация базы данных"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    # ... остальной код

# ==================== КОНФИГУРАЦИЯ ====================
# Токен бота от @BotFather
TOKEN = "8943340622:AAEya3H_fcqIrdEBV84qNXcKsS-U75XguYw"

# ID владельца (ваш Telegram ID)
OWNER_ID = 1643532283  # ЗАМЕНИТЕ НА ВАШ ID

# Создаём бота
bot = telebot.TeleBot(TOKEN)


# ==================== БАЗА ДАННЫХ ====================

def init_db():
    """Инициализация базы данных"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()

    # Таблица пользователей
    c.execute('''
              CREATE TABLE IF NOT EXISTS users
              (
                  user_id
                  INTEGER
                  PRIMARY
                  KEY,
                  username
                  TEXT,
                  added_by
                  INTEGER,
                  date_added
                  TEXT
              )
              ''')

    # Таблица банка
    c.execute('''
              CREATE TABLE IF NOT EXISTS bank
              (
                  id
                  INTEGER
                  PRIMARY
                  KEY
                  AUTOINCREMENT,
                  user_id
                  INTEGER,
                  skin_name
                  TEXT,
                  quality
                  TEXT,
                  souvenir
                  INTEGER
                  DEFAULT
                  0,
                  stattrak
                  INTEGER
                  DEFAULT
                  0,
                  price
                  REAL,
                  trade_ban
                  INTEGER
                  DEFAULT
                  0,
                  unban_date
                  TEXT,
                  source
                  TEXT,
                  source_id
                  INTEGER,
                  date_added
                  TEXT,
                  unique_id
                  TEXT
                  UNIQUE
              )
              ''')

    # Таблица крафтов
    c.execute('''
              CREATE TABLE IF NOT EXISTS crafts
              (
                  id
                  INTEGER
                  PRIMARY
                  KEY
                  AUTOINCREMENT,
                  user_id
                  INTEGER,
                  used_skins
                  TEXT,
                  received_skin
                  TEXT,
                  received_quality
                  TEXT,
                  received_souvenir
                  INTEGER
                  DEFAULT
                  0,
                  received_stattrak
                  INTEGER
                  DEFAULT
                  0,
                  invested_price
                  REAL,
                  received_price
                  REAL,
                  profit
                  REAL,
                  date
                  TEXT
              )
              ''')

    # Таблица сделокgit --versiondir cs2-skins-list\
    c.execute('''
              CREATE TABLE IF NOT EXISTS trades
              (
                  id
                  INTEGER
                  PRIMARY
                  KEY
                  AUTOINCREMENT,
                  user_id
                  INTEGER,
                  type
                  TEXT,
                  skin_name
                  TEXT,
                  quality
                  TEXT,
                  souvenir
                  INTEGER
                  DEFAULT
                  0,
                  stattrak
                  INTEGER
                  DEFAULT
                  0,
                  price
                  REAL,
                  date
                  TEXT
              )
              ''')

    # Таблица для хранения цены покупки (не меняется)
    c.execute('''
              CREATE TABLE IF NOT EXISTS purchase_history
              (
                  id
                  INTEGER
                  PRIMARY
                  KEY
                  AUTOINCREMENT,
                  user_id
                  INTEGER,
                  skin_name
                  TEXT,
                  quality
                  TEXT,
                  souvenir
                  INTEGER
                  DEFAULT
                  0,
                  stattrak
                  INTEGER
                  DEFAULT
                  0,
                  purchase_price
                  REAL,
                  purchase_date
                  TEXT
              )
              ''')

    conn.commit()
    conn.close()


# ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================

def is_authorized(user_id):
    """Проверка авторизации пользователя"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('SELECT user_id FROM users WHERE user_id = ?', (user_id,))
    result = c.fetchone()
    conn.close()
    return result is not None or user_id == OWNER_ID


def add_user(user_id, username, added_by):
    """Добавление пользователя"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('''
              INSERT
              OR IGNORE INTO users (user_id, username, added_by, date_added)
        VALUES (?, ?, ?, ?)
              ''', (user_id, username, added_by, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def generate_unique_id():
    """Генерация уникального ID для скина"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))


def get_quality_emoji(quality):
    """Эмодзи для качества"""
    emojis = {
        'FN': '🌟',
        'MW': '✨',
        'FT': '🔶',
        'WW': '🔸',
        'BS': '💀'
    }
    return emojis.get(quality, '🎯')


def format_skin_with_ban(skin):
    """Форматирование скина с отображением трейд-бана"""
    base = f"{get_quality_emoji(skin['quality'])} {skin['skin_name']} ({skin['quality']}) - {skin['price']:,.2f}₽ [ID: {skin['unique_id']}]"

    if skin.get('trade_ban', 0) == 1:
        try:
            unban_date = datetime.strptime(skin['unban_date'], '%d.%m.%Y %H:%M')
            base += f"\n   🔒 Трейд-бан до: {unban_date.strftime('%d.%m.%Y %H:%M')}"
        except:
            base += "\n   🔒 Трейд-бан активен"
    else:
        base += "\n   🔓 Разбанен"

    return base


def format_skin_short(skin):
    """Краткое форматирование скина"""
    stattrak_text = '🔫 ' if skin.get('stattrak', 0) else ''
    souvenir_text = '🎁 ' if skin.get('souvenir', 0) else ''
    return f"{get_quality_emoji(skin['quality'])} {souvenir_text}{stattrak_text}{skin['skin_name']} ({skin['quality']})"


# ==================== БАЗОВЫЕ ФУНКЦИИ БАНКА ====================

def get_bank_items(user_id, filter_type='all'):
    """Получение скинов из банка с фильтрацией"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()

    query = 'SELECT * FROM bank WHERE user_id = ?'
    params = [user_id]

    if filter_type == 'stattrak':
        query += ' AND stattrak = 1'
    elif filter_type == 'souvenir':
        query += ' AND souvenir = 1'
    elif filter_type == 'trade_ban':
        query += ' AND trade_ban = 1'
    elif filter_type == 'no_trade_ban':
        query += ' AND trade_ban = 0'

    c.execute(query, params)
    items = c.fetchall()
    conn.close()
    return items


def get_bank_stats(user_id):
    """Статистика банка"""
    items = get_bank_items(user_id)

    if not items:
        return None

    total_items = len(items)
    total_price = sum(item[6] for item in items)
    max_price_item = max(items, key=lambda x: x[6])

    stattraks = sum(1 for item in items if item[5] == 1)
    souvenirs = sum(1 for item in items if item[4] == 1)
    trade_bans = sum(1 for item in items if item[8] == 1)

    return {
        'total_items': total_items,
        'total_price': total_price,
        'max_price': max_price_item[6],
        'max_price_name': max_price_item[2],
        'stattraks': stattraks,
        'souvenirs': souvenirs,
        'trade_bans': trade_bans,
        'avg_price': total_price / total_items if total_items > 0 else 0
    }


def add_skin_to_bank(user_id, skin_name, quality, souvenir, stattrak, price,
                     trade_ban, unban_date, source, source_id):
    """Добавление скина в банк"""
    unique_id = generate_unique_id()
    date_added = datetime.now().isoformat()

    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('''
              INSERT INTO bank (user_id, skin_name, quality, souvenir, stattrak, price,
                                trade_ban, unban_date, source, source_id, date_added, unique_id)
              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
              ''', (user_id, skin_name, quality, souvenir, stattrak, price,
                    trade_ban, unban_date, source, source_id, date_added, unique_id))
    conn.commit()
    conn.close()
    return unique_id


def delete_skin_from_bank(user_id, unique_id):
    """Удаление скина из банка по уникальному ID"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('DELETE FROM bank WHERE user_id = ? AND unique_id = ?', (user_id, unique_id))
    deleted = c.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


def update_skin_price(user_id, unique_id, new_price):
    """Обновление цены скина в банке"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('''
              UPDATE bank
              SET price = ?
              WHERE user_id = ?
                AND unique_id = ?
              ''', (new_price, user_id, unique_id))
    updated = c.rowcount > 0
    conn.commit()
    conn.close()
    return updated


def get_skin_by_unique_id(user_id, unique_id):
    """Получение скина по уникальному ID"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('SELECT * FROM bank WHERE user_id = ? AND unique_id = ?', (user_id, unique_id))
    result = c.fetchone()
    conn.close()
    return result


# ==================== ФУНКЦИИ ДЛЯ КРАФТОВ ====================

def add_craft(user_id, used_skins, received_skin, received_quality, received_souvenir,
              received_stattrak, invested_price, received_price):
    """Добавление крафта"""
    profit = received_price - invested_price
    date = datetime.now().isoformat()

    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('''
              INSERT INTO crafts (user_id, used_skins, received_skin, received_quality,
                                  received_souvenir, received_stattrak, invested_price,
                                  received_price, profit, date)
              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
              ''', (user_id, json.dumps(used_skins), received_skin, received_quality,
                    received_souvenir, received_stattrak, invested_price, received_price, profit, date))
    craft_id = c.lastrowid
    conn.commit()
    conn.close()

    # Добавляем полученный скин в банк (без трейд-бана пока не знаем)
    add_skin_to_bank(user_id, received_skin, received_quality, received_souvenir,
                     received_stattrak, received_price, 0, '', 'craft', craft_id)

    return craft_id, profit


def get_craft_stats(user_id):
    """Статистика крафтов"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('''
              SELECT COUNT(*), SUM(profit), MAX(profit)
              FROM crafts
              WHERE user_id = ?
              ''', (user_id,))
    result = c.fetchone()
    conn.close()

    if not result or result[0] == 0:
        return None

    return {
        'total': result[0],
        'total_profit': result[1] or 0,
        'max_profit': result[2] or 0
    }


def get_monthly_stats_crafts(user_id):
    """Статистика крафтов по месяцам"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('''
              SELECT strftime('%Y-%m', date) as month,
               COUNT(*),
               SUM(profit)
              FROM crafts
              WHERE user_id = ?
              GROUP BY month
              ORDER BY month DESC
                  LIMIT 12
              ''', (user_id,))
    result = c.fetchall()
    conn.close()
    return result


# ==================== ФУНКЦИИ ДЛЯ СДЕЛОК ====================

def add_trade(user_id, trade_type, skin_name, quality, souvenir, stattrak, price):
    """Добавление сделки"""
    date = datetime.now().isoformat()

    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('''
              INSERT INTO trades (user_id, type, skin_name, quality, souvenir, stattrak, price, date)
              VALUES (?, ?, ?, ?, ?, ?, ?, ?)
              ''', (user_id, trade_type, skin_name, quality, souvenir, stattrak, price, date))
    trade_id = c.lastrowid
    conn.commit()
    conn.close()

    # Если покупка - добавляем в банк и в историю покупок
    if trade_type == 'buy':
        # Сохраняем цену покупки отдельно
        conn = sqlite3.connect('cs2_trader.db')
        c = conn.cursor()
        c.execute('''
                  INSERT INTO purchase_history (user_id, skin_name, quality, souvenir, stattrak, purchase_price,
                                                purchase_date)
                  VALUES (?, ?, ?, ?, ?, ?, ?)
                  ''', (user_id, skin_name, quality, souvenir, stattrak, price, date))
        conn.commit()
        conn.close()

        # Добавляем в банк (без трейд-бана, его добавим отдельной функцией)
        add_skin_to_bank(user_id, skin_name, quality, souvenir, stattrak, price, 0, '', 'purchase', trade_id)

    return trade_id


def get_trade_stats(user_id):
    """Статистика торговли"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()

    c.execute('''
              SELECT COUNT(*), SUM(price)
              FROM trades
              WHERE user_id = ?
                AND type = 'buy'
              ''', (user_id,))
    buy_result = c.fetchone()

    c.execute('''
              SELECT COUNT(*), SUM(price)
              FROM trades
              WHERE user_id = ?
                AND type = 'sell'
              ''', (user_id,))
    sell_result = c.fetchone()

    conn.close()

    return {
        'buy_count': buy_result[0] or 0,
        'buy_total': buy_result[1] or 0,
        'sell_count': sell_result[0] or 0,
        'sell_total': sell_result[1] or 0
    }


def get_monthly_stats_trades(user_id):
    """Статистика торговли по месяцам"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('''
              SELECT strftime('%Y-%m', date) as month,
               SUM(CASE WHEN type = 'buy' THEN price ELSE 0 END) as buys,
               SUM(CASE WHEN type = 'sell' THEN price ELSE 0 END) as sells
              FROM trades
              WHERE user_id = ?
              GROUP BY month
              ORDER BY month DESC
                  LIMIT 12
              ''', (user_id,))
    result = c.fetchall()
    conn.close()
    return result


def get_purchase_price(user_id, skin_name, quality, souvenir, stattrak):
    """Получение цены покупки скина (последней)"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('''
              SELECT purchase_price
              FROM purchase_history
              WHERE user_id = ?
                AND skin_name = ?
                AND quality = ?
                AND souvenir = ?
                AND stattrak = ?
              ORDER BY purchase_date DESC LIMIT 1
              ''', (user_id, skin_name, quality, souvenir, stattrak))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None


# ==================== ФУНКЦИИ ДЛЯ ГРАФИКА ====================

def generate_capital_graph(user_id):
    """Генерация текстового графика роста капитала"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()

    # Получаем историю крафтов и сделок по дням
    c.execute('''
              SELECT date, profit
              FROM crafts
              WHERE user_id = ?
              UNION ALL
              SELECT date, CASE WHEN type = 'sell' THEN price ELSE -price
              END as profit
        FROM trades WHERE user_id = ?
        ORDER BY date
              ''', (user_id, user_id))

    history = c.fetchall()
    conn.close()

    if not history:
        return "📊 Недостаточно данных для построения графика."

    # Группируем по дням
    daily_totals = {}
    for date_str, profit in history:
        day = date_str[:10]  # YYYY-MM-DD
        daily_totals[day] = daily_totals.get(day, 0) + (profit or 0)

    # Сортируем по дате
    sorted_days = sorted(daily_totals.items())
    if len(sorted_days) < 3:
        return "📊 Недостаточно данных для построения графика (нужно минимум 3 дня)."

    # Берём последние 20 дней
    days = sorted_days[-20:]

    # Вычисляем накопленный капитал
    capital = 0
    capital_history = []
    for day, profit in days:
        capital += profit
        capital_history.append((day, capital))

    # Нормализуем для графика
    if not capital_history:
        return "📊 Нет данных."

    min_cap = min(c[1] for c in capital_history)
    max_cap = max(c[1] for c in capital_history)
    range_cap = max_cap - min_cap if max_cap != min_cap else 1

    # Строим график
    graph = "📈 **График роста капитала**\n\n"
    graph += f"💰 Текущий капитал: {capital:,.2f}₽\n"
    graph += f"📊 Период: {len(days)} дней\n\n"

    # Максимальная высота графика - 10 строк
    height = 10
    width = min(len(capital_history), 20)

    # Вычисляем шаг
    if width > 20:
        step = width // 20
        display_data = capital_history[-20:]
    else:
        display_data = capital_history

    # Строим строки графика
    for row in range(height, -1, -1):
        threshold = min_cap + (range_cap * row / height)
        line = "█" if row == height else "│"
        for i, (day, cap) in enumerate(display_data):
            if i == 0 and row != height:
                if row == height - 1:
                    line += " "
                else:
                    line += " "
            elif cap >= threshold:
                line += "█"
            else:
                line += " "
        graph += line + "\n"

    # Добавляем шкалу
    graph += "└" + "─" * (len(display_data) + 1) + "\n"

    # Добавляем даты
    date_line = " "
    for day, cap in display_data:
        date_line += day[5:7] + "/" + day[8:10] + " "  # MM/DD
    graph += date_line + "\n"

    # Добавляем значения
    value_line = ""
    for day, cap in display_data:
        value_line += f"{cap:,.0f} "
    graph += value_line[:50] + "..."

    return graph


# ==================== ФУНКЦИИ ДЛЯ ЭКСПОРТА CSV ====================

def export_to_csv(user_id):
    """Экспорт всех данных в CSV"""
    filename = f"export_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()

    # Экспортируем банк
    c.execute('SELECT * FROM bank WHERE user_id = ?', (user_id,))
    bank_data = c.fetchall()

    # Экспортируем крафты
    c.execute('SELECT * FROM crafts WHERE user_id = ?', (user_id,))
    craft_data = c.fetchall()

    # Экспортируем сделки
    c.execute('SELECT * FROM trades WHERE user_id = ?', (user_id,))
    trade_data = c.fetchall()

    conn.close()

    # Создаём CSV
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)

        # Банк
        writer.writerow(['=== БАНК ==='])
        writer.writerow(['ID', 'Название', 'Качество', 'Сувенирный', 'StatTrak', 'Цена',
                         'Трейд-бан', 'Дата разбана', 'Источник', 'Уникальный ID'])
        for row in bank_data:
            writer.writerow(row)
        writer.writerow([])

        # Крафты
        writer.writerow(['=== КРАФТЫ ==='])
        writer.writerow(['ID', 'Использованные скины', 'Полученный скин', 'Вложено', 'Получено', 'Прибыль', 'Дата'])
        for row in craft_data:
            writer.writerow(row)
        writer.writerow([])

        # Сделки
        writer.writerow(['=== СДЕЛКИ ==='])
        writer.writerow(['ID', 'Тип', 'Название', 'Качество', 'Сувенирный', 'StatTrak', 'Цена', 'Дата'])
        for row in trade_data:
            writer.writerow(row)

    return filename


# ==================== ФУНКЦИЯ ДЛЯ ПРОВЕРКИ РАЗБАНА ====================

def check_unban_notifications():
    """Проверка скинов, у которых наступило время разбана"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()

    # Ищем скины, у которых наступила дата разбана, но ещё не отправлено уведомление
    c.execute('''
              SELECT user_id, skin_name, quality, souvenir, stattrak, price, unique_id
              FROM bank
              WHERE trade_ban = 1
                AND unban_date IS NOT NULL
                AND unban_date != ''
          AND datetime(unban_date) <= datetime('now')
          AND notified_unban = 0
              ''')

    items = c.fetchall()

    if items:
        for item in items:
            user_id = item[0]
            skin_name = item[1]
            quality = item[2]
            souvenir = item[3]
            stattrak = item[4]
            price = item[5]
            unique_id = item[6]

            # Отправляем уведомление
            try:
                msg = f"""
🔓 **СКИН РАЗБАНЕН!**

📌 {skin_name} ({quality})
{'🎁 Сувенирный' if souvenir else ''}
{'🔫 StatTrak' if stattrak else ''}
💰 Цена: {price:,.2f}₽
🆔 ID: {unique_id}

✅ Теперь скин можно продавать!
"""
                bot.send_message(user_id, msg, parse_mode='Markdown')

                # Помечаем, что уведомление отправлено
                c2 = conn.cursor()
                c2.execute('''
                           UPDATE bank
                           SET notified_unban = 1
                           WHERE user_id = ?
                             AND unique_id = ?
                           ''', (user_id, unique_id))
                c2.commit()
                c2.close()

            except Exception as e:
                print(f"Ошибка отправки уведомления: {e}")

    conn.close()


# ==================== КЛАВИАТУРЫ ====================

def get_main_keyboard():
    keyboard = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn1 = types.KeyboardButton('📦 Крафты')
    btn2 = types.KeyboardButton('💰 Торговля')
    btn3 = types.KeyboardButton('🏦 Банк')
    btn4 = types.KeyboardButton('📊 Статистика')
    btn5 = types.KeyboardButton('📈 График капитала')
    btn6 = types.KeyboardButton('❓ Помощь')
    btn7 = types.KeyboardButton('👥 Пользователи')
    keyboard.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7)
    return keyboard


def get_craft_keyboard():
    keyboard = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn1 = types.KeyboardButton('➕ Добавить крафт')
    btn2 = types.KeyboardButton('📋 Список крафтов')
    btn3 = types.KeyboardButton('📊 Статистика крафтов')
    btn4 = types.KeyboardButton('📈 Статистика по месяцам')
    btn5 = types.KeyboardButton('🔙 Назад')
    keyboard.add(btn1, btn2, btn3, btn4, btn5)
    return keyboard


def get_trade_keyboard():
    keyboard = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn1 = types.KeyboardButton('🛒 Купить скин')
    btn2 = types.KeyboardButton('💸 Продать скин')
    btn3 = types.KeyboardButton('📋 История сделок')
    btn4 = types.KeyboardButton('📊 Статистика торговли')
    btn5 = types.KeyboardButton('📈 Статистика по месяцам')
    btn6 = types.KeyboardButton('🔙 Назад')
    keyboard.add(btn1, btn2, btn3, btn4, btn5, btn6)
    return keyboard


def get_bank_keyboard():
    keyboard = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn1 = types.KeyboardButton('📋 Все скины')
    btn2 = types.KeyboardButton('🔫 StatTrak')
    btn3 = types.KeyboardButton('🎁 Сувенирные')
    btn4 = types.KeyboardButton('🔒 С трейд-баном')
    btn5 = types.KeyboardButton('🔓 Без трейд-бана')
    btn6 = types.KeyboardButton('📊 Статистика банка')
    btn7 = types.KeyboardButton('🔍 Поиск по названию')
    btn8 = types.KeyboardButton('💰 Изменить цену')
    btn9 = types.KeyboardButton('🗑️ Удалить скин')
    btn10 = types.KeyboardButton('🔙 Назад')
    keyboard.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn8, btn9, btn10)
    return keyboard


def get_yes_no_keyboard():
    keyboard = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn1 = types.KeyboardButton('Да')
    btn2 = types.KeyboardButton('Нет')
    keyboard.add(btn1, btn2)
    return keyboard


def get_quality_keyboard():
    keyboard = types.ReplyKeyboardMarkup(row_width=3, resize_keyboard=True)
    btn1 = types.KeyboardButton('FN (Прямо с завода)')
    btn2 = types.KeyboardButton('MW (Немного поношенное)')
    btn3 = types.KeyboardButton('FT (После полевых испытаний)')
    btn4 = types.KeyboardButton('WW (Сильно поношенное)')
    btn5 = types.KeyboardButton('BS (Закалённое в боях)')
    keyboard.add(btn1, btn2, btn3, btn4, btn5)
    return keyboard


def get_quality_short(quality_text):
    quality_map = {
        'FN (Прямо с завода)': 'FN',
        'MW (Немного поношенное)': 'MW',
        'FT (После полевых испытаний)': 'FT',
        'WW (Сильно поношенное)': 'WW',
        'BS (Закалённое в боях)': 'BS'
    }
    return quality_map.get(quality_text, quality_text)


# ==================== КОМАНДЫ БОТА ====================

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    username = message.from_user.username or str(user_id)

    init_db()

    # Проверяем авторизацию
    if user_id == OWNER_ID:
        # Владелец добавляется автоматически
        add_user(user_id, username, OWNER_ID)
        welcome_text = """
🎯 **Добро пожаловать, Владелец!**

Вы создали этого бота. Теперь вы можете:
• Добавлять других пользователей командой /adduser @username
• Удалять пользователей командой /removeuser @username
• Просматривать всех пользователей командой /users

📌 **Основные разделы:**
📦 Крафты — учёт контрактов обмена
💰 Торговля — учёт покупок и продаж
🏦 Банк — все ваши скины

Используйте кнопки ниже для навигации.
"""
        bot.send_message(message.chat.id, welcome_text, parse_mode='Markdown', reply_markup=get_main_keyboard())
    elif is_authorized(user_id):
        welcome_text = """
🎯 **Добро пожаловать в бота для учёта CS2!**

Вы были приглашены владельцем бота.
Используйте кнопки ниже для навигации.
"""
        bot.send_message(message.chat.id, welcome_text, parse_mode='Markdown', reply_markup=get_main_keyboard())
    else:
        bot.send_message(message.chat.id, "❌ У вас нет доступа к этому боту. Обратитесь к владельцу.")


# ==================== КОМАНДЫ ДЛЯ ВЛАДЕЛЬЦА ====================

@bot.message_handler(commands=['adduser'])
def add_user_command(message):
    user_id = message.from_user.id

    if user_id != OWNER_ID:
        bot.reply_to(message, "❌ Только владелец может добавлять пользователей.")
        return

    try:
        parts = message.text.split()
        if len(parts) < 2:
            bot.reply_to(message, "❌ Использование: /adduser @username")
            return

        username = parts[1].replace('@', '')

        # Ищем пользователя в Telegram
        try:
            user = bot.get_chat(username)
            new_user_id = user.id
            add_user(new_user_id, username, OWNER_ID)
            bot.reply_to(message, f"✅ Пользователь @{username} добавлен!")
        except:
            bot.reply_to(message, f"❌ Пользователь @{username} не найден в Telegram.")

    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")


@bot.message_handler(commands=['removeuser'])
def remove_user_command(message):
    user_id = message.from_user.id

    if user_id != OWNER_ID:
        bot.reply_to(message, "❌ Только владелец может удалять пользователей.")
        return

    try:
        parts = message.text.split()
        if len(parts) < 2:
            bot.reply_to(message, "❌ Использование: /removeuser @username")
            return

        username = parts[1].replace('@', '')

        conn = sqlite3.connect('cs2_trader.db')
        c = conn.cursor()
        c.execute('DELETE FROM users WHERE username = ?', (username,))
        conn.commit()
        conn.close()

        bot.reply_to(message, f"✅ Пользователь @{username} удалён!")

    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")


@bot.message_handler(commands=['users'])
def list_users_command(message):
    user_id = message.from_user.id

    if user_id != OWNER_ID:
        bot.reply_to(message, "❌ Только владелец может просматривать пользователей.")
        return

    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('SELECT user_id, username, date_added FROM users')
    users = c.fetchall()
    conn.close()

    if not users:
        bot.reply_to(message, "📭 Пока нет добавленных пользователей.")
        return

    response = "👥 **Список пользователей:**\n\n"
    for u in users:
        response += f"• {u[1]} (ID: {u[0]}) - добавлен {u[2][:10]}\n"

    bot.reply_to(message, response, parse_mode='Markdown')


# ==================== ОБРАБОТЧИКИ КНОПОК ====================

@bot.message_handler(func=lambda message: message.text == '📦 Крафты')
def crafts_menu(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return
    bot.send_message(message.chat.id, '📦 **Раздел Крафты**\nВыберите действие:',
                     parse_mode='Markdown', reply_markup=get_craft_keyboard())


@bot.message_handler(func=lambda message: message.text == '💰 Торговля')
def trade_menu(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return
    bot.send_message(message.chat.id, '💰 **Раздел Торговля**\nВыберите действие:',
                     parse_mode='Markdown', reply_markup=get_trade_keyboard())


@bot.message_handler(func=lambda message: message.text == '🏦 Банк')
def bank_menu(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return
    bot.send_message(message.chat.id, '🏦 **Раздел Банк**\nВыберите действие:',
                     parse_mode='Markdown', reply_markup=get_bank_keyboard())


@bot.message_handler(func=lambda message: message.text == '📊 Статистика')
def stats_menu(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return

    user_id = message.from_user.id

    craft_stats = get_craft_stats(user_id)
    trade_stats = get_trade_stats(user_id)
    bank_stats = get_bank_stats(user_id)

    response = "📊 **Общая статистика**\n\n"

    if craft_stats:
        response += f"📦 **Крафты:**\n"
        response += f"  • Всего: {craft_stats['total']}\n"
        response += f"  • Прибыль: {craft_stats['total_profit']:+,.2f}₽\n"
        response += f"  • Лучший: {craft_stats['max_profit']:+,.2f}₽\n\n"
    else:
        response += "📦 **Крафты:** нет данных\n\n"

    if trade_stats:
        response += f"💰 **Торговля:**\n"
        response += f"  • Покупок: {trade_stats['buy_count']} на {trade_stats['buy_total']:,.2f}₽\n"
        response += f"  • Продаж: {trade_stats['sell_count']} на {trade_stats['sell_total']:,.2f}₽\n\n"
    else:
        response += "💰 **Торговля:** нет данных\n\n"

    if bank_stats:
        response += f"🏦 **Банк:**\n"
        response += f"  • Всего скинов: {bank_stats['total_items']}\n"
        response += f"  • Общая стоимость: {bank_stats['total_price']:,.2f}₽\n"
        response += f"  • Самый дорогой: {bank_stats['max_price_name']} ({bank_stats['max_price']:,.2f}₽)\n"
        response += f"  • С трейд-баном: {bank_stats['trade_bans']}\n"
    else:
        response += "🏦 **Банк:** пуст"

    bot.send_message(message.chat.id, response, parse_mode='Markdown', reply_markup=get_main_keyboard())


@bot.message_handler(func=lambda message: message.text == '📈 График капитала')
def capital_graph(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return

    user_id = message.from_user.id
    graph = generate_capital_graph(user_id)
    bot.send_message(message.chat.id, graph, parse_mode='Markdown', reply_markup=get_main_keyboard())


@bot.message_handler(func=lambda message: message.text == '❓ Помощь')
def help_button(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return

    help_text = """
📖 **Помощь по боту**

**📦 Крафты:**
• Добавить крафт — выбрать скины из банка
• Список крафтов — все контракты
• Статистика — общая статистика
• Статистика по месяцам — разбивка

**💰 Торговля:**
• Купить скин — добавить в банк
• Продать скин — выбрать из банка
• История сделок — все покупки и продажи
• Статистика — потрачено и заработано

**🏦 Банк:**
• Все скины — полный список
• StatTrak — только StatTrak
• Сувенирные — только сувенирные
• С трейд-баном — забаненные
• Без трейд-бана — разбаненные
• Изменить цену — обновить текущую цену
• Удалить скин — по ID

**👤 Владелец:**
• /adduser @username — добавить пользователя
• /removeuser @username — удалить пользователя
• /users — список пользователей
"""
    bot.send_message(message.chat.id, help_text, parse_mode='Markdown', reply_markup=get_main_keyboard())


@bot.message_handler(func=lambda message: message.text == '👥 Пользователи')
def users_button(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return

    user_id = message.from_user.id
    if user_id != OWNER_ID:
        bot.reply_to(message, "❌ Только владелец может просматривать пользователей.")
        return

    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()
    c.execute('SELECT user_id, username, date_added FROM users')
    users = c.fetchall()
    conn.close()

    if not users:
        bot.reply_to(message, "📭 Пока нет добавленных пользователей.", reply_markup=get_main_keyboard())
        return

    response = "👥 **Список пользователей:**\n\n"
    for u in users:
        response += f"• {u[1]} (ID: {u[0]}) - добавлен {u[2][:10]}\n"

    bot.reply_to(message, response, parse_mode='Markdown', reply_markup=get_main_keyboard())


@bot.message_handler(func=lambda message: message.text == '🔙 Назад')
def back_to_main(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return
    bot.send_message(message.chat.id, '🔙 Возврат в главное меню',
                     reply_markup=get_main_keyboard())


# ==================== КРАФТЫ ====================

# Состояния для крафтов
craft_states = {}


@bot.message_handler(func=lambda message: message.text == '➕ Добавить крафт')
def start_craft(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return

    user_id = message.from_user.id
    bank_items = get_bank_items(user_id)

    if not bank_items:
        bot.send_message(message.chat.id, '❌ В вашем банке нет скинов для крафта.\nСначала купите скины!',
                         reply_markup=get_craft_keyboard())
        return

    craft_states[user_id] = {'step': 'select_skins', 'selected': []}

    response = "🎯 **Выберите скины для крафта**\n\n"
    response += "Отправьте номера скинов через запятую (например: 1, 3, 5)\n\n"

    for i, item in enumerate(bank_items, 1):
        skin_info = {
            'id': item[0],
            'skin_name': item[2],
            'quality': item[3],
            'souvenir': item[4],
            'stattrak': item[5],
            'price': item[6],
            'trade_ban': item[8],
            'unban_date': item[9],
            'unique_id': item[12] if len(item) > 12 else ''
        }
        response += f"{i}. {format_skin_with_ban(skin_info)}\n"

    bot.send_message(message.chat.id, response, parse_mode='Markdown')


@bot.message_handler(
    func=lambda message: message.text and message.from_user.id in craft_states and craft_states[message.from_user.id][
        'step'] == 'select_skins')
def process_craft_select(message):
    user_id = message.from_user.id
    try:
        indices = [int(x.strip()) for x in message.text.split(',')]
        bank_items = get_bank_items(user_id)

        if any(i < 1 or i > len(bank_items) for i in indices):
            bot.send_message(message.chat.id, '❌ Неверные номера. Попробуйте снова.')
            return

        selected = [bank_items[i - 1] for i in indices]
        craft_states[user_id]['selected'] = selected

        used_names = []
        total_price = 0
        for item in selected:
            used_names.append(f"{item[2]} ({item[3]})")
            total_price += item[6]

        craft_states[user_id]['used_names'] = used_names
        craft_states[user_id]['invested_price'] = total_price

        response = f"✅ Выбрано {len(selected)} скинов:\n"
        for name in used_names:
            response += f"  • {name}\n"
        response += f"\n💰 Общая стоимость: {total_price:,.2f}₽\n\n"
        response += "Теперь введите название скина, который вы получили:"

        craft_states[user_id]['step'] = 'enter_received_name'
        bot.send_message(message.chat.id, response)

    except ValueError:
        bot.send_message(message.chat.id, '❌ Неверный формат. Введите номера через запятую.')


@bot.message_handler(func=lambda message: message.from_user.id in craft_states and craft_states[message.from_user.id][
    'step'] == 'enter_received_name')
def process_craft_received_name(message):
    user_id = message.from_user.id
    craft_states[user_id]['received_name'] = message.text
    craft_states[user_id]['step'] = 'enter_received_quality'

    bot.send_message(message.chat.id, '📊 Выберите качество полученного скина:',
                     reply_markup=get_quality_keyboard())


@bot.message_handler(func=lambda message: message.from_user.id in craft_states and craft_states[message.from_user.id][
    'step'] == 'enter_received_quality')
def process_craft_received_quality(message):
    user_id = message.from_user.id
    quality_short = get_quality_short(message.text)
    craft_states[user_id]['received_quality'] = quality_short
    craft_states[user_id]['step'] = 'enter_received_souvenir'

    bot.send_message(message.chat.id, '🎁 Полученный скин сувенирный?',
                     reply_markup=get_yes_no_keyboard())


@bot.message_handler(func=lambda message: message.from_user.id in craft_states and craft_states[message.from_user.id][
    'step'] == 'enter_received_souvenir')
def process_craft_received_souvenir(message):
    user_id = message.from_user.id
    craft_states[user_id]['received_souvenir'] = 1 if message.text == 'Да' else 0
    craft_states[user_id]['step'] = 'enter_received_stattrak'

    bot.send_message(message.chat.id, '🔫 Полученный скин StatTrak?',
                     reply_markup=get_yes_no_keyboard())


@bot.message_handler(func=lambda message: message.from_user.id in craft_states and craft_states[message.from_user.id][
    'step'] == 'enter_received_stattrak')
def process_craft_received_stattrak(message):
    user_id = message.from_user.id
    craft_states[user_id]['received_stattrak'] = 1 if message.text == 'Да' else 0
    craft_states[user_id]['step'] = 'enter_received_price'

    bot.send_message(message.chat.id, '💰 Введите стоимость полученного скина (в рублях):')


@bot.message_handler(func=lambda message: message.from_user.id in craft_states and craft_states[message.from_user.id][
    'step'] == 'enter_received_price')
def process_craft_received_price(message):
    user_id = message.from_user.id
    try:
        received_price = float(message.text.replace(',', '.'))
        craft_states[user_id]['received_price'] = received_price

        used_names = craft_states[user_id]['used_names']
        invested_price = craft_states[user_id]['invested_price']
        received_name = craft_states[user_id]['received_name']
        received_quality = craft_states[user_id]['received_quality']
        received_souvenir = craft_states[user_id]['received_souvenir']
        received_stattrak = craft_states[user_id]['received_stattrak']

        # Добавляем крафт
        craft_id, profit = add_craft(
            user_id, used_names, received_name, received_quality,
            received_souvenir, received_stattrak, invested_price, received_price
        )

        # Удаляем использованные скины из банка
        selected = craft_states[user_id]['selected']
        conn = sqlite3.connect('cs2_trader.db')
        c = conn.cursor()
        for item in selected:
            c.execute('DELETE FROM bank WHERE id = ?', (item[0],))
        conn.commit()
        conn.close()

        # Теперь добавляем трейд-бан для полученного скина
        # Находим последний добавленный скин (крафт)
        conn = sqlite3.connect('cs2_trader.db')
        c = conn.cursor()
        c.execute('''
                  SELECT unique_id
                  FROM bank
                  WHERE user_id = ?
                    AND source = 'craft'
                    AND source_id = ?
                  ORDER BY id DESC LIMIT 1
                  ''', (user_id, craft_id))
        result = c.fetchone()
        conn.close()

        response = f"""
✅ **Крафт добавлен!**

📥 Использовано: {len(selected)} скинов
💰 Вложено: {invested_price:,.2f}₽
📤 Получено: {received_name} ({received_quality})
{'🎁 Сувенирный' if received_souvenir else ''}
{'🔫 StatTrak' if received_stattrak else ''}
💰 Стоимость: {received_price:,.2f}₽

**Прибыль: {profit:+,.2f}₽ ({profit / invested_price * 100:+.1f}%)**

🏦 Полученный скин добавлен в банк!

Теперь вы можете добавить трейд-бан для этого скина:
• Если нужно — используйте команду /setban [ID] [дата время]
"""
        bot.send_message(message.chat.id, response, parse_mode='Markdown', reply_markup=get_craft_keyboard())

        del craft_states[user_id]

    except ValueError:
        bot.send_message(message.chat.id, '❌ Введите корректное число.')


# ==================== ТОРГОВЛЯ ====================

trade_states = {}


@bot.message_handler(func=lambda message: message.text == '🛒 Купить скин')
def start_buy(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return

    user_id = message.from_user.id
    trade_states[user_id] = {'step': 'buy_name'}
    bot.send_message(message.chat.id, '📝 Введите название скина:')


@bot.message_handler(func=lambda message: message.text == '💸 Продать скин')
def start_sell(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ У вас нет доступа.")
        return

    user_id = message.from_user.id
    bank_items = get_bank_items(user_id)

    if not bank_items:
        bot.send_message(message.chat.id, '❌ В вашем банке нет скинов для продажи.',
                         reply_markup=get_trade_keyboard())
        return

    trade_states[user_id] = {'step': 'sell_select'}

    response = "💸 **Выберите скин для продажи**\n\n"
    response += "Отправьте номер скина:\n\n"

    for i, item in enumerate(bank_items, 1):
        skin_info = {
            'id': item[0],
            'skin_name': item[2],
            'quality': item[3],
            'souvenir': item[4],
            'stattrak': item[5],
            'price': item[6],
            'trade_ban': item[8],
            'unban_date': item[9],
            'unique_id': item[12] if len(item) > 12 else ''
        }
        # Показываем только разбаненные или без трейд-бана
        if skin_info['trade_ban'] == 1:
            response += f"{i}. {format_skin_with_ban(skin_info)} ⚠️ ТРЕЙД-БАН\n"
        else:
            response += f"{i}. {format_skin_with_ban(skin_info)}\n"

    bot.send_message(message.chat.id, response, parse_mode='Markdown')


# ==================== ЗАПУСК ПОТОКА ДЛЯ ПРОВЕРКИ РАЗБАНА ====================

def unban_checker_loop():
    """Поток для проверки разбана скинов"""
    while True:
        try:
            check_unban_notifications()
        except Exception as e:
            print(f"Ошибка в проверке разбана: {e}")
        time.sleep(60)  # Проверяем каждую минуту


# ==================== ЗАПУСК БОТА ====================

if __name__ == "__main__":
    init_db()

    # Добавляем владельца в базу
    add_user(OWNER_ID, "Owner", OWNER_ID)

    # Запускаем поток для проверки разбана
    unban_thread = threading.Thread(target=unban_checker_loop, daemon=True)
    unban_thread.start()

    print("🚀 Бот запущен!")
    print("🤖 Бот для учёта CS2 контрактов")
    print("👑 Владелец ID:", OWNER_ID)
    print("=" * 40)

    bot.infinity_polling()