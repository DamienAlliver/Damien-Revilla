import sqlite3
import os

DB_PATH = "memo.db"

class DBManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._initialize_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _initialize_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT,
                    is_guest BOOLEAN DEFAULT 0
                )
            """)
            
            # Progress table
            cursor.execute("PRAGMA table_info(progress)")
            columns = [col[1] for col in cursor.fetchall()]
            if len(columns) > 0 and "mode" not in columns:
                cursor.execute("ALTER TABLE progress RENAME TO old_progress")
                cursor.execute('''
                    CREATE TABLE progress (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        mode TEXT NOT NULL,
                        level INTEGER NOT NULL,
                        completed BOOLEAN DEFAULT 0,
                        best_time REAL DEFAULT NULL,
                        best_clicks INTEGER DEFAULT 0,
                        score INTEGER DEFAULT 0,
                        FOREIGN KEY(user_id) REFERENCES users(id),
                        UNIQUE(user_id, mode, level)
                    )
                ''')
                cursor.execute('''
                    INSERT INTO progress (user_id, mode, level, completed, best_time, best_clicks, score)
                    SELECT user_id, 'Classic', level, completed, best_time, 0, 0 FROM old_progress
                ''')
                cursor.execute("DROP TABLE old_progress")
            else:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS progress (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        mode TEXT NOT NULL,
                        level INTEGER NOT NULL,
                        completed BOOLEAN DEFAULT 0,
                        best_time REAL DEFAULT NULL,
                        best_clicks INTEGER DEFAULT 0,
                        score INTEGER DEFAULT 0,
                        FOREIGN KEY(user_id) REFERENCES users(id),
                        UNIQUE(user_id, mode, level)
                    )
                """)
            
            # Settings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    user_id INTEGER PRIMARY KEY,
                    theme TEXT DEFAULT 'Dark',
                    bgm_muted BOOLEAN DEFAULT 0,
                    sfx_muted BOOLEAN DEFAULT 0,
                    volume REAL DEFAULT 1.0,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            """)
            
            # hash existing plaintext
            cursor.execute("SELECT id, password FROM users WHERE is_guest = 0 AND password IS NOT NULL")
            for uid, pwd in cursor.fetchall():
                if len(pwd) < 64:
                    import hashlib
                    hashed = hashlib.sha256(pwd.encode()).hexdigest()
                    cursor.execute("UPDATE users SET password = ? WHERE id = ?", (hashed, uid))
                    
            conn.commit()

    # --- User operations ---
    def create_guest(self, nickname):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, password, is_guest) VALUES (?, ?, 1)", (nickname, ""))
            conn.commit()
            return cursor.lastrowid

    def create_user(self, username, password):
        import hashlib
        hashed_pw = hashlib.sha256(password.encode()).hexdigest()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO users (username, password, is_guest) VALUES (?, ?, 0)", (username, hashed_pw))
                conn.commit()
                return cursor.lastrowid
            except sqlite3.IntegrityError:
                return None  # Username exists

    def get_user_by_username(self, username):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            return cursor.fetchone()

    def get_user_by_id(self, user_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            return cursor.fetchone()

    def convert_guest_to_user(self, guest_id, new_username, password):
        import hashlib
        hashed_pw = hashlib.sha256(password.encode()).hexdigest()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    UPDATE users 
                    SET username = ?, password = ?, is_guest = 0 
                    WHERE id = ? AND is_guest = 1
                """, (new_username, hashed_pw, guest_id))
                conn.commit()
                return cursor.rowcount > 0
            except sqlite3.IntegrityError:
                return False

    def get_all_users(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, is_guest FROM users")
            return cursor.fetchall()

    # --- Progress operations ---
    def get_progress(self, user_id, mode="Classic"):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT level, completed, best_time, best_clicks, score FROM progress WHERE user_id = ? AND mode = ?", (user_id, mode))
            return cursor.fetchall()
            
    def update_progress(self, user_id, mode, level, best_time, best_clicks, score):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT best_time, best_clicks, score FROM progress WHERE user_id=? AND mode=? AND level=?", (user_id, mode, level))
            result = cursor.fetchone()
            if result:
                b_time = min(best_time, result[0]) if result[0] and result[0] > 0 else best_time
                b_clicks = min(best_clicks, result[1]) if result[1] and result[1] > 0 else best_clicks
                b_score = max(score, result[2]) if result[2] else score
            else:
                b_time, b_clicks, b_score = best_time, best_clicks, score

            cursor.execute("""
                INSERT INTO progress (user_id, mode, level, completed, best_time, best_clicks, score)
                VALUES (?, ?, ?, 1, ?, ?, ?)
                ON CONFLICT(user_id, mode, level) DO UPDATE SET
                best_time = excluded.best_time,
                best_clicks = excluded.best_clicks,
                score = excluded.score,
                completed = 1
            """, (user_id, mode, level, b_time, b_clicks, b_score))
            conn.commit()

    # --- Settings operations ---
    def get_settings(self, user_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT theme, bgm_muted, sfx_muted, volume FROM settings WHERE user_id = ?", (user_id,))
            result = cursor.fetchone()
            if result:
                return {"theme": result[0], "bgm_muted": bool(result[1]), "sfx_muted": bool(result[2]), "volume": result[3]}
            return {"theme": "Dark", "bgm_muted": False, "sfx_muted": False, "volume": 1.0}

    def update_settings(self, user_id, theme, bgm_muted, sfx_muted, volume):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO settings (user_id, theme, bgm_muted, sfx_muted, volume)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                theme = excluded.theme,
                bgm_muted = excluded.bgm_muted,
                sfx_muted = excluded.sfx_muted,
                volume = excluded.volume
            """, (user_id, theme, bgm_muted, sfx_muted, volume))
            conn.commit()

# Testing DB init when run standalone
if __name__ == "__main__":
    db = DBManager()
    print("Database initialized.")
