# dao.py
import sqlite3
from contextlib import closing

DB_PATH = "library.db"

def connect():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def query(sql, params=(), one=False):
    with closing(connect()) as conn:
        cur = conn.execute(sql, params)
        rv = cur.fetchall()
        conn.commit()
        return (rv[0] if rv else None) if one else rv

def execute(sql, params=()):
    with closing(connect()) as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid
