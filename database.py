import sqlite3
import json
from datetime import datetime

DB_PATH = "skincare.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            subcategory TEXT NOT NULL,
            brand TEXT NOT NULL,
            product_name TEXT NOT NULL,
            ingredients TEXT DEFAULT '[]',
            time_of_use TEXT NOT NULL DEFAULT '両方',
            memo TEXT DEFAULT '',
            sort_order INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migration: add sort_order if not exists
    try:
        c.execute("ALTER TABLE items ADD COLUMN sort_order INTEGER DEFAULT 0")
    except Exception:
        pass

    conn.commit()
    conn.close()

def insert_item(category, subcategory, brand, product_name, ingredients, time_of_use, memo):
    conn = get_connection()
    c = conn.cursor()
    ingredients_json = json.dumps(ingredients, ensure_ascii=False)
    c.execute("""
        INSERT INTO items (category, subcategory, brand, product_name, ingredients, time_of_use, memo, sort_order, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, (SELECT COALESCE(MAX(sort_order),0)+1 FROM items), ?)
    """, (category, subcategory, brand, product_name, ingredients_json, time_of_use, memo, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_all_items():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM items ORDER BY sort_order ASC, created_at ASC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    for row in rows:
        try:
            row["ingredients"] = json.loads(row["ingredients"])
        except Exception:
            row["ingredients"] = []
    return rows

def get_items_by_time(time_of_use):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM items WHERE time_of_use=? OR time_of_use='両方' ORDER BY sort_order ASC, created_at ASC",
        (time_of_use,)
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    for row in rows:
        try:
            row["ingredients"] = json.loads(row["ingredients"])
        except Exception:
            row["ingredients"] = []
    return rows

def delete_item(item_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM items WHERE id=?", (item_id,))
    conn.commit()
    conn.close()

def update_item(item_id, category, subcategory, brand, product_name, ingredients, time_of_use, memo):
    conn = get_connection()
    c = conn.cursor()
    ingredients_json = json.dumps(ingredients, ensure_ascii=False)
    c.execute("""
        UPDATE items SET category=?, subcategory=?, brand=?, product_name=?, ingredients=?, time_of_use=?, memo=?
        WHERE id=?
    """, (category, subcategory, brand, product_name, ingredients_json, time_of_use, memo, item_id))
    conn.commit()
    conn.close()

def update_sort_order(item_id, new_order):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE items SET sort_order=? WHERE id=?", (new_order, item_id))
    conn.commit()
    conn.close()

def get_item_by_id(item_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM items WHERE id=?", (item_id,))
    row = c.fetchone()
    conn.close()
    if row:
        row = dict(row)
        try:
            row["ingredients"] = json.loads(row["ingredients"])
        except Exception:
            row["ingredients"] = []
        return row
    return None
