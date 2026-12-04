from PyQt6.QtWidgets import (QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                             QMessageBox, QPushButton, QVBoxLayout)

import db


class CategoriesDialog(QDialog):
    "дбавить/удалить категорию"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Категории")
        self.resize(320, 380)

        self.list_widget = QListWidget()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Название новой категории")

        add_btn = QPushButton("Добавить")
        add_btn.clicked.connect(self.add_category)
        del_btn = QPushButton("Удалить выбранную")
        del_btn.clicked.connect(self.delete_category)
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        buttons.addWidget(add_btn)
        buttons.addWidget(del_btn)
        buttons.addStretch()
        buttons.addWidget(close_btn)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Список категорий:"))
        layout.addWidget(self.list_widget)
        layout.addWidget(self.name_edit)
        layout.addLayout(buttons)
        self.setLayout(layout)

        self.load_categories()

    def load_categories(self):
        self.list_widget.clear()
        for row in db.get_categories():
            self.list_widget.addItem(str(row["id"]) + ": " + row["name"])

    def add_category(self):
        name = self.name_edit.text().strip()
        if name == "":
            QMessageBox.warning(self, "Ошибка", "Введите название категории")
            return
        if db.add_category(name):
            self.name_edit.clear()
            self.load_categories()
        else:
            QMessageBox.warning(self, "Ошибка", "Такая категория уже есть")

    def delete_category(self):
        item = self.list_widget.currentItem()
        if item is None:
            QMessageBox.information(self, "Подсказка", "Сначала выберите категорию")
            return

        category_id = int(item.text().split(":")[0])
        answer = QMessageBox.question(
            self, "Удаление",
            "Удалить категорию? Рецепты останутся, но станут без категории.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            db.delete_category(category_id)
            self.load_categories()
