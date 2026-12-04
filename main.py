import sys

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import (QApplication, QComboBox, QFileDialog, QHBoxLayout, QLabel,
                             QLineEdit, QMainWindow, QMessageBox, QPushButton, QTableWidget,
                             QTableWidgetItem, QVBoxLayout, QWidget)

import db
import utils
from categories import CategoriesDialog
from edit_form import EditRecipeDialog
from recipe_form import RecipeDialog


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Кулинарная книга")
        self.resize(900, 600)
        self.recipe_ids = []  # id рецептов в том же порядке как строки в таблице

        self.create_menu()

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Поиск по названию...")
        self.search_edit.textChanged.connect(self.refresh_table)

        self.category_box = QComboBox()
        self.category_box.currentIndexChanged.connect(self.refresh_table)

        add_btn = QPushButton("Добавить рецепт")
        add_btn.clicked.connect(self.add_recipe)
        cat_btn = QPushButton("Категории")
        cat_btn.clicked.connect(self.open_categories)

        top = QHBoxLayout()
        top.addWidget(QLabel("Поиск:"))
        top.addWidget(self.search_edit)
        top.addWidget(QLabel("Категория:"))
        top.addWidget(self.category_box)
        top.addWidget(add_btn)
        top.addWidget(cat_btn)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Название", "Категория", "Время", "Порции"])
        self.table.setIconSize(QSize(48, 36))
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        for i, width in enumerate((380, 180, 110, 80)):
            self.table.setColumnWidth(i, width)
        self.table.cellDoubleClicked.connect(self.on_double_click)

        open_btn = QPushButton("Открыть")
        open_btn.clicked.connect(self.open_recipe)
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.refresh_table)

        bottom = QHBoxLayout()
        bottom.addWidget(open_btn)
        bottom.addWidget(refresh_btn)
        bottom.addStretch()

        layout = QVBoxLayout()
        layout.addLayout(top)
        layout.addWidget(self.table)
        layout.addLayout(bottom)

        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

        self.fill_categories()
        self.refresh_table()

    def create_menu(self):
        menu = self.menuBar()

        file_menu = menu.addMenu("Файл")
        file_menu.addAction("Экспорт в CSV...", self.export_csv)
        file_menu.addAction("Импорт из CSV...", self.import_csv)
        file_menu.addSeparator()
        file_menu.addAction("Выход", self.close)

        recipe_menu = menu.addMenu("Рецепты")
        recipe_menu.addAction("Добавить рецепт", self.add_recipe)
        recipe_menu.addAction("Категории", self.open_categories)

        help_menu = menu.addMenu("Справка")
        help_menu.addAction("О программе", self.show_about)

    def fill_categories(self):
        "перезаполнение выпадающего списка категорий"
        self.category_box.blockSignals(True)
        current = self.category_box.currentData()
        self.category_box.clear()
        self.category_box.addItem("Все категории", None)
        for row in db.get_categories():
            self.category_box.addItem(row["name"], row["id"])
        index = self.category_box.findData(current)
        if index >= 0:
            self.category_box.setCurrentIndex(index)
        self.category_box.blockSignals(False)

    def refresh_table(self):
        "перечитывание рецептов из дб и заполнение таблицы"
        rows = db.get_recipes(self.search_edit.text().strip(), self.category_box.currentData())
        self.table.setRowCount(len(rows))
        self.recipe_ids = []

        for i, row in enumerate(rows):
            self.recipe_ids.append(row["id"])

            title_item = QTableWidgetItem(row["title"])
            title_item.setIcon(QIcon(utils.photo_path(row["photo"])))
            self.table.setItem(i, 0, title_item)
            self.table.setItem(i, 1, QTableWidgetItem(row["category_name"] or "—"))
            self.table.setItem(i, 2, QTableWidgetItem(utils.format_time(row["cook_time"])))

            portions_item = QTableWidgetItem(str(row["portions"]))
            portions_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 3, portions_item)

        self.statusBar().showMessage("Найдено рецептов: " + str(len(rows)))

    def add_recipe(self):
        dialog = EditRecipeDialog(parent=self)
        if dialog.exec():
            self.refresh_table()

    def open_categories(self):
        dialog = CategoriesDialog(self)
        dialog.exec()
        # если категории поменялись обнвление списка и таблицы
        self.fill_categories()
        self.refresh_table()

    def on_double_click(self, row, column):
        self.table.selectRow(row)
        self.open_recipe()

    def open_recipe(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self.recipe_ids):
            QMessageBox.information(self, "Подсказка", "Выберите рецепт в таблице")
            return

        recipe_id = self.recipe_ids[row]
        dialog = RecipeDialog(recipe_id, self)
        dialog.exec()

        if dialog.action == "edit":
            edit_dialog = EditRecipeDialog(recipe_id, self)
            if edit_dialog.exec():
                self.refresh_table()
        elif dialog.action == "delete":
            self.refresh_table()

    def export_csv(self):
        rows = db.get_recipes(self.search_edit.text().strip(), self.category_box.currentData())
        if len(rows) == 0:
            QMessageBox.information(self, "Экспорт", "Нечего экспортировать")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить в CSV", "recipes.csv", "CSV файлы (*.csv)")
        if not path:
            return
        utils.export_csv(rows, path)
        QMessageBox.information(self, "Готово", "Сохранено рецептов: " + str(len(rows)))

    def import_csv(self):
        path, _ = QFileDialog.getOpenFileName(self, "Открыть CSV", "", "CSV файлы (*.csv)")
        if not path:
            return
        try:
            lines = utils.read_csv(path)
        except Exception as error:
            QMessageBox.warning(self, "Ошибка", "Не удалось прочитать файл:\n" + str(error))
            return

        categories = {}
        for row in db.get_categories():
            categories[row["name"].lower()] = row["id"]

        added = 0
        for line in lines:
            title = line[0].strip()
            if not title:
                continue
            category_name = line[1].strip() if len(line) > 1 else ""
            category_id = categories.get(category_name.lower())

            try:
                cook_time = int(line[2]) if len(line) > 2 and line[2].strip() else 0
            except ValueError:
                cook_time = 0
            try:
                portions = int(line[3]) if len(line) > 3 and line[3].strip() else 2
            except ValueError:
                portions = 2

            db.save_recipe({
                "title": title,
                "category_id": category_id,
                "description": line[4].strip() if len(line) > 4 else "",
                "steps": "",
                "photo": "",
                "cook_time": cook_time,
                "portions": portions,
            })
            added += 1

        self.refresh_table()
        QMessageBox.information(self, "Импорт", "Добавлено рецептов: " + str(added))

    def show_about(self):
        QMessageBox.about(
            self, "О программе",
            "Кулинарная книга\n\nМыслинский Денис\n"
            "Yandex Liceum 2026-27 Python")


def main():
    db.init_db()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
