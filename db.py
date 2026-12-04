import os
import sqlite3
import sys


if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "cookbook.db")
IMAGES_DIR = os.path.join(BASE_DIR, "images")


def connect():
    """Открывает соединение с базой."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    "создание таблицы и примеров в 1 запуск"
    conn = connect()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS recipes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL, category_id INTEGER, description TEXT,
        steps TEXT, photo TEXT, cook_time INTEGER, portions INTEGER)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS ingredients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        recipe_id INTEGER NOT NULL, name TEXT NOT NULL, amount TEXT)""")
    conn.commit()

    if cur.execute("SELECT COUNT(*) FROM categories").fetchone()[0] == 0:
        for name in ("Супы", "Горячее", "Салаты", "Десерты"):
            cur.execute("INSERT INTO categories (name) VALUES (?)", (name,))

    demo = [
        ("Борщ", 1, "Классический борщ со свёклой и капустой.",
         "1. Сварить бульон.\n2. Добавить свёклу и капусту.\n3. Варить 20 минут.",
         "borsch.png", 90, 4, [("Свёкла", "2 шт."), ("Капуста", "200 г"), ("Мясо", "300 г")]),
        ("Паста с сыром", 2, "Быстрый ужин на скорую руку.",
         "1. Отварить пасту.\n2. Смешать с сыром и сливками.",
         "pasta.png", 25, 2, [("Паста", "250 г"), ("Сыр", "100 г"), ("Сливки", "150 мл")]),
    ]
    if cur.execute("SELECT COUNT(*) FROM recipes").fetchone()[0] == 0:
        for title, cat, desc, steps, photo, minutes, portions, ings in demo:
            cur.execute(
                "INSERT INTO recipes (title, category_id, description, steps, photo, cook_time, portions) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (title, cat, desc, steps, photo, minutes, portions))
            recipe_id = cur.lastrowid
            for name, amount in ings:
                cur.execute(
                    "INSERT INTO ingredients (recipe_id, name, amount) VALUES (?, ?, ?)",
                    (recipe_id, name, amount))
    conn.commit()
    conn.close()


# ---------- категории ----------

def get_categories():
    conn = connect()
    rows = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    conn.close()
    return rows


def add_category(name):
    "тру если категория добавилась "
    conn = connect()
    try:
        conn.execute("INSERT INTO categories (name) VALUES (?)", (name.strip(),))
        conn.commit()
        result = True
    except sqlite3.IntegrityError:
        result = False
    conn.close()
    return result


def delete_category(category_id):
    conn = connect()
    # то что не удаляет рецепты а прсто без категории
    conn.execute("UPDATE recipes SET category_id = NULL WHERE category_id = ?", (category_id,))
    conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
    conn.commit()
    conn.close()


# ---------- рецепты ----------

def get_recipes(search="", category_id=None):
    conn = connect()
    sql = ("SELECT r.*, c.name AS category_name FROM recipes r "
           "LEFT JOIN categories c ON c.id = r.category_id WHERE 1 = 1")
    params = []
    if search:
        sql += " AND (r.title LIKE ? OR r.description LIKE ?)"
        params += ["%" + search + "%", "%" + search + "%"]
    if category_id:
        sql += " AND r.category_id = ?"
        params.append(category_id)
    sql += " ORDER BY r.title"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return rows


def get_recipe(recipe_id):
    conn = connect()
    row = conn.execute(
        "SELECT r.*, c.name AS category_name FROM recipes r "
        "LEFT JOIN categories c ON c.id = r.category_id WHERE r.id = ?",
        (recipe_id,)).fetchone()
    conn.close()
    return row


def save_recipe(data, recipe_id=None):
    "добавляет рецепт или обновляет существующий и возвращает id"
    conn = connect()
    cur = conn.cursor()
    values = (data["title"], data["category_id"], data["description"], data["steps"],
              data["photo"], data["cook_time"], data["portions"])
    if recipe_id is None:
        cur.execute(
            "INSERT INTO recipes (title, category_id, description, steps, photo, cook_time, portions) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)", values)
        recipe_id = cur.lastrowid
    else:
        cur.execute(
            "UPDATE recipes SET title = ?, category_id = ?, description = ?, steps = ?, "
            "photo = ?, cook_time = ?, portions = ? WHERE id = ?", values + (recipe_id,))
    conn.commit()
    conn.close()
    return recipe_id


def delete_recipe(recipe_id):
    conn = connect()
    conn.execute("DELETE FROM ingredients WHERE recipe_id = ?", (recipe_id,))
    conn.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    conn.commit()
    conn.close()


# ---------- ингредиенты ----------

def get_ingredients(recipe_id):
    conn = connect()
    rows = conn.execute(
        "SELECT * FROM ingredients WHERE recipe_id = ? ORDER BY id", (recipe_id,)).fetchall()
    conn.close()
    return rows


def save_ingredients(recipe_id, items):
    "items - список пар (фрматом название, количество"
    conn = connect()
    conn.execute("DELETE FROM ingredients WHERE recipe_id = ?", (recipe_id,))
    for name, amount in items:
        conn.execute("INSERT INTO ingredients (recipe_id, name, amount) VALUES (?, ?, ?)",
                     (recipe_id, name, amount))
    conn.commit()
    conn.close()
