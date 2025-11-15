# controllers/BookManager.py
from dao import query, execute

class BookManager:
    def __init__(self):
        pass

    def list(self):
        rows = query("SELECT * FROM books ORDER BY title")
        return [dict(r) for r in rows]

    def get(self, book_id):
        row = query("SELECT * FROM books WHERE id = ?", (book_id,), one=True)
        return dict(row) if row else None

    def search(self, keyword):
        kw = f"%{keyword}%"
        rows = query("SELECT * FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY title", (kw, kw))
        return [dict(r) for r in rows]

    def add(self, title, author, total, description):
        available = int(total)
        return execute("INSERT INTO books (title, author, total, available, description) VALUES (?,?,?,?,?)",
                       (title, author, total, available, description))

    def update(self, book_id, title, author, total, description):
        book = self.get(book_id)
        if not book:
            return False
        diff = int(total) - int(book["total"])
        new_available = int(book["available"]) + diff
        if new_available < 0:
            new_available = 0
        execute("UPDATE books SET title=?, author=?, total=?, available=?, description=? WHERE id=?",
                (title, author, total, new_available, description, book_id))
        return True

    def delete(self, book_id):
        execute("DELETE FROM books WHERE id=?", (book_id,))
        execute("DELETE FROM reservations WHERE book_id=?", (book_id,))
        return True

    def reserve(self, user_id, book_id):
        book = self.get(book_id)
        if not book or int(book["available"]) <= 0:
            return False
        rid = execute("INSERT OR IGNORE INTO reservations (user_id, book_id) VALUES (?,?)", (user_id, book_id))
        if rid:
            execute("UPDATE books SET available = available - 1 WHERE id = ?", (book_id,))
            return True
        return False

    def return_book(self, user_id, book_id):
        row = query("SELECT id FROM reservations WHERE user_id=? AND book_id=? AND returned=0", (user_id, book_id), one=True)
        if not row:
            return False
        execute("UPDATE reservations SET returned=1 WHERE id=?", (row["id"],))
        execute("UPDATE books SET available = available + 1 WHERE id=?", (book_id,))
        return True

    def reserved_by_user(self, user_id):
        row = query("SELECT GROUP_CONCAT(book_id) as book_ids FROM reservations WHERE user_id=? AND returned=0", (user_id,), one=True)
        if not row or row["book_ids"] is None:
            return []
        return [int(x) for x in row["book_ids"].split(",")]
