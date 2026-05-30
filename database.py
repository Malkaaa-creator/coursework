import sqlite3
from datetime import datetime, timedelta

DB_NAME = 'attendance.db'


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    # Таблица посещаемости
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            timestamp DATETIME,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    conn.commit()
    conn.close()


def get_or_create_user(name):
    # Возвращает ID пользователя по имени, создавая запись, если её нет.
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE name = ?", (name,))
    result = cursor.fetchone()

    if result:
        user_id = result[0]
    else:
        cursor.execute("INSERT INTO users (name) VALUES (?)", (name,))
        conn.commit()
        user_id = cursor.lastrowid

    conn.close()
    return user_id


def log_attendance(name):
    # Записывает посещение, если с прошлой отметки прошло больше 5 минут.
    user_id = get_or_create_user(name)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Проверка последней записи для этого пользователя
    cursor.execute("SELECT timestamp FROM attendance WHERE user_id = ? ORDER BY timestamp DESC LIMIT 1", (user_id,))
    last_record = cursor.fetchone()

    should_log = True
    if last_record:
        last_time = datetime.strptime(last_record[0], '%Y-%m-%d %H:%M:%S.%f')
        if datetime.now() - last_time < timedelta(minutes=5):
            should_log = False

    if should_log:
        now = datetime.now()
        cursor.execute("INSERT INTO attendance (user_id, timestamp) VALUES (?, ?)", (user_id, now))
        conn.commit()
        print(f" system >> Отметка для {name} сохранена в БД.")

    conn.close()


if __name__ == "__main__":
    init_db()
    print("База данных готова.")
