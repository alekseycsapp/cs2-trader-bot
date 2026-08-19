import sqlite3


def fix_database():
    """Добавление недостающих колонок в базу данных"""
    conn = sqlite3.connect('cs2_trader.db')
    c = conn.cursor()

    # Проверяем существующие колонки
    c.execute("PRAGMA table_info(bank)")
    columns = [col[1] for col in c.fetchall()]
    print(f"Существующие колонки: {columns}")

    # Добавляем недостающие колонки
    if 'trade_ban' not in columns:
        c.execute('ALTER TABLE bank ADD COLUMN trade_ban INTEGER DEFAULT 0')
        print("✅ Добавлена колонка trade_ban")

    if 'unban_date' not in columns:
        c.execute('ALTER TABLE bank ADD COLUMN unban_date TEXT')
        print("✅ Добавлена колонка unban_date")

    if 'notified_unban' not in columns:
        c.execute('ALTER TABLE bank ADD COLUMN notified_unban INTEGER DEFAULT 0')
        print("✅ Добавлена колонка notified_unban")

    # Добавляем колонку unique_id, если её нет
    if 'unique_id' not in columns:
        c.execute('ALTER TABLE bank ADD COLUMN unique_id TEXT UNIQUE')
        print("✅ Добавлена колонка unique_id")

    conn.commit()
    conn.close()
    print("✅ База данных обновлена")


if __name__ == "__main__":
    fix_database()