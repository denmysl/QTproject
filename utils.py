import csv
import os
import shutil
import time

import db


def copy_photo(src_path):
    "копирование картинки в папку images и возврат имя файла"
    if not src_path:
        return ""
    ext = os.path.splitext(src_path)[1].lower()
    if ext not in (".png", ".jpg", ".jpeg", ".bmp"):
        ext = ".png"
    # имя из времени чтобы файлы не перезаписывали друг друга
    name = "photo_" + str(int(time.time())) + ext
    shutil.copyfile(src_path, os.path.join(db.IMAGES_DIR, name))
    return name


def photo_path(photo_name):
    "фулл путь к картинке либо заглушке"
    if photo_name:
        full = os.path.join(db.IMAGES_DIR, photo_name)
        if os.path.exists(full):
            return full
    return os.path.join(db.IMAGES_DIR, "default.png")


def format_time(minutes):
    if not minutes:
        return "—"
    if minutes < 60:
        return str(minutes) + " мин"
    return str(minutes // 60) + " ч " + str(minutes % 60) + " мин"


def export_csv(rows, path):
    "цсв"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Название", "Категория", "Время, мин", "Порции", "Описание"])
        for row in rows:
            writer.writerow([row["title"], row["category_name"] or "", row["cook_time"],
                             row["portions"], row["description"] or ""])


def read_csv(path):
    "рид цсв и возварт бещ заголовка"
    items = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f, delimiter=";")
        next(reader, None)  # скип заголовок
        for line in reader:
            if len(line) > 0 and line[0].strip() != "":
                items.append(line)
    return items
