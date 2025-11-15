# init_db.py
from dao import connect
from werkzeug.security import generate_password_hash

def init():
    conn = connect()
    cur = conn.cursor()

    cur.executescript("""
    DROP TABLE IF EXISTS users;
    DROP TABLE IF EXISTS books;
    DROP TABLE IF EXISTS reservations;

    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        is_admin INTEGER DEFAULT 0,
        bio TEXT DEFAULT ''
    );

    CREATE TABLE books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT,
        total INTEGER DEFAULT 1,
        available INTEGER DEFAULT 1,
        description TEXT DEFAULT ''
    );

    CREATE TABLE reservations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        book_id INTEGER NOT NULL,
        reserved_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        returned INTEGER DEFAULT 0,
        UNIQUE(user_id, book_id) ON CONFLICT IGNORE,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(book_id) REFERENCES books(id)
    );
    """)

    admin_pw = generate_password_hash("admin123")
    user_pw = generate_password_hash("user123")

    cur.execute("INSERT INTO users (name, email, password_hash, is_admin) VALUES (?,?,?,1)",
                ("Admin", "admin@lms.local", admin_pw))
    cur.execute("INSERT INTO users (name, email, password_hash, is_admin) VALUES (?,?,?,0)",
                ("Demo User", "user@lms.local", user_pw))

    books = [
        ("Clean Code", "Robert C. Martin", 3, 3, "A handbook of agile software craftsmanship."),
        ("Introduction to Algorithms", "Cormen et al.", 2, 2, "Algorithms textbook."),
        ("The Pragmatic Programmer", "Andy Hunt", 1, 1, "Classic programming guide.")
    ]
    cur.executemany("INSERT INTO books (title, author, total, available, description) VALUES (?,?,?,?,?)", books)
    conn.commit()
    conn.close()
    print("Initialized DB with sample data.")

if __name__ == '__main__':
    init()

