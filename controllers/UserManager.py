# controllers/UserManager.py
from dao import query, execute
from werkzeug.security import generate_password_hash, check_password_hash

class UserManager:
    def __init__(self):
        pass

    def signup(self, name, email, password):
        existing = query("SELECT id FROM users WHERE email = ?", (email,), one=True)
        if existing:
            return "exists"
        ph = generate_password_hash(password)
        uid = execute("INSERT INTO users (name, email, password_hash) VALUES (?,?,?)", (name, email, ph))
        return uid

    def signin(self, email, password):
        row = query("SELECT * FROM users WHERE email = ?", (email,), one=True)
        if not row:
            return None
        if check_password_hash(row["password_hash"], password):
            return dict(row)
        return None

    def get(self, user_id):
        row = query("SELECT id, name, email, is_admin, bio FROM users WHERE id = ?", (user_id,), one=True)
        return dict(row) if row else None

    def update(self, user_id, name, email, password, bio):
        if password:
            ph = generate_password_hash(password)
            execute("UPDATE users SET name=?, email=?, password_hash=?, bio=? WHERE id=?", (name, email, ph, bio, user_id))
        else:
            execute("UPDATE users SET name=?, email=?, bio=? WHERE id=?", (name, email, bio, user_id))
        return True

    def list(self):
        rows = query("SELECT id, name, email, is_admin FROM users")
        return [dict(r) for r in rows]
