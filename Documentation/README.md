# Кулинарная книга

ПРОЕКТ 

Yandex Liceum 2026-27

Мыслинский Денис

## Запуск

Python 3.10+

### windows 

```bat
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python main.py
```

### macOos или linux

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```



При первом запуске создаётся файл `cookbook.db` и добавляются
две категории-примера с рецептами

## Структура

| Файл | Назгачение|
|---|---|
| main.py| мэйн виндоу, таблица рецептов, поиск, импорт и экспорт CSV |
| db.py| работа с sqlite (конкретно categories, recipes, ingredients) |
| recipe_form.py | окно просмотра рецепта |
| edit_form.py | добавление и редакт рецептов|
| categories.py | управление категориями |
| utils.py| картинки, форматирование времени, csv|
| images/ | картинки рецептов |
| cookbook.db | бд (автосоздание при запусе)|


