import sqlite3
import pandas as pd
from datetime import datetime
import os

DB_NAME = 'attendance.db'


def export_to_excel():
    if not os.path.exists(DB_NAME):
        print("База данных не найдена!")
        return

    conn = sqlite3.connect(DB_NAME)

    # Запрос данных
    query = '''
        SELECT u.name AS 'ФИО', a.timestamp AS 'Время'
        FROM attendance a
        JOIN users u ON a.user_id = u.id
    '''

    try:
        df = pd.read_sql_query(query, conn)

        if df.empty:
            print("---")
            print("В базе данных еще нет записей о посещаемости!")
            print("Сначала запусти main.py и покажи лицо камере.")
            print("---")
            return

        # Генерируем имя файла
        filename = f"report_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.xlsx"

        # Используем движок 'openpyxl'
        df.to_excel(filename, index=False, engine='openpyxl')

        print(f"Готово! Файл сохранен как: {os.path.abspath(filename)}")

    except Exception as e:
        print(f"Ошибка при экспорте: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    export_to_excel()
