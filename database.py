import sqlite3
from config import config


class Database:
    def __init__(self, db_file=None):
        self.db_file = db_file or config.DB_FILE
        self.init_database()

    def init_database(self):

        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()


        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                text TEXT NOT NULL,
                photo_id TEXT,
                delay INTEGER DEFAULT 0,
                is_selected BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')


        cursor.execute('''
            CREATE TABLE IF NOT EXISTS request_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                channel_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        conn.commit()
        conn.close()

    def add_message(self, name: str, text: str, photo_id: str = None, delay: int = 0) -> int:

        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO messages (name, text, photo_id, delay, is_selected)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, text, photo_id, delay, 0))

        msg_id = cursor.lastrowid

        cursor.execute("SELECT COUNT(*) FROM messages WHERE is_selected = 1")
        selected_count = cursor.fetchone()[0]

        if selected_count == 0:
            cursor.execute("UPDATE messages SET is_selected = 1 WHERE id = ?", (msg_id,))

        conn.commit()
        conn.close()
        return msg_id

    def get_messages(self):
        conn = sqlite3.connect(self.db_file)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM messages ORDER BY id")
        rows = cursor.fetchall()
        conn.close()

        messages = []
        for row in rows:
            messages.append(dict(row))
        return messages

    def get_message(self, message_id: int):
        conn = sqlite3.connect(self.db_file)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM messages WHERE id = ?", (message_id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            return dict(row)
        return None

    def get_selected_message(self):
        conn = sqlite3.connect(self.db_file)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM messages WHERE is_selected = 1")
        row = cursor.fetchone()
        conn.close()

        if row:
            return dict(row)
        return None

    def set_selected_message(self, message_id: int) -> bool:
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()

        cursor.execute("UPDATE messages SET is_selected = 0")

        cursor.execute("UPDATE messages SET is_selected = 1 WHERE id = ?", (message_id,))

        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success

    def update_message(self, message_id: int, **kwargs) -> bool:

        if not kwargs:
            return False

        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()

        if 'text' in kwargs:
            cursor.execute("UPDATE messages SET text = ? WHERE id = ?",
                           (kwargs['text'], message_id))

        if 'delay' in kwargs:
            cursor.execute("UPDATE messages SET delay = ? WHERE id = ?",
                           (kwargs['delay'], message_id))

        if 'name' in kwargs:
            cursor.execute("UPDATE messages SET name = ? WHERE id = ?",
                           (kwargs['name'], message_id))

        if 'photo_id' in kwargs:
            cursor.execute("UPDATE messages SET photo_id = ? WHERE id = ?",
                           (kwargs['photo_id'], message_id))

        conn.commit()
        conn.close()
        return True

    def delete_message(self, message_id: int) -> bool:

        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()

        cursor.execute("SELECT is_selected FROM messages WHERE id = ?", (message_id,))
        result = cursor.fetchone()

        if result and result[0] == 1:
            cursor.execute("DELETE FROM messages WHERE id = ?", (message_id,))

            cursor.execute("SELECT id FROM messages ORDER BY id LIMIT 1")
            first_msg = cursor.fetchone()

            if first_msg:
                cursor.execute("UPDATE messages SET is_selected = 1 WHERE id = ?", (first_msg[0],))
        else:
            cursor.execute("DELETE FROM messages WHERE id = ?", (message_id,))

        conn.commit()
        conn.close()
        return True

    def log_request(self, user_id: int, username: str, first_name: str, last_name: str, channel_id: str):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO request_logs (user_id, username, first_name, last_name, channel_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, username, first_name, last_name, channel_id))

        conn.commit()
        conn.close()

    def get_statistics(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM messages")
        total_messages = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COUNT(*) FROM request_logs")
        total_requests = cursor.fetchone()[0] or 0

        conn.close()

        return {
            'total_messages': total_messages,
            'total_requests': total_requests
        }


db = Database()