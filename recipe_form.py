from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (QDialog, QHBoxLayout, QHeaderView, QLabel, QMessageBox,
                             QPushButton, QTableWidget, QTableWidgetItem, QTextEdit,
                             QVBoxLayout)

import db
import utils


class RecipeDialog(QDialog):
    "окно просмотра рецепта"

    def __init__(self, recipe_id, parent=None):
        super().__init__(parent)
        self.recipe_id = recipe_id
        self.action = None  # сюда пишем edit или delete
        self.setWindowTitle("Просмотр рецепта")
        self.resize(520, 600)

        self.recipe = db.get_recipe(recipe_id)
        if self.recipe is None:
            QMessageBox.warning(self, "Ошибка", "Рецепт не найден")
            self.reject()
            return

        title = QLabel(self.recipe["title"])
        font = title.font()
        font.setPointSize(16)
        font.setBold(True)
        title.setFont(font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # картинка
        self.photo = QLabel()
        self.photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.photo.setFixedHeight(220)
        pixmap = QPixmap(utils.photo_path(self.recipe["photo"]))
        if not pixmap.isNull():
            self.photo.setPixmap(pixmap.scaled(460, 210, Qt.AspectRatioMode.KeepAspectRatio,
                                               Qt.TransformationMode.SmoothTransformation))

        # краткая информация
        info = QLabel("Категория: " + (self.recipe["category_name"] or "без категории")
                      + "   |   Время: " + utils.format_time(self.recipe["cook_time"])
                      + "   |   Порции: " + str(self.recipe["portions"]))
        info.setWordWrap(True)

        description = QLabel(self.recipe["description"] or "")
        description.setWordWrap(True)

        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Ингредиент", "Количество"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setMaximumHeight(160)
        self.fill_ingredients()

        self.steps = QTextEdit()
        self.steps.setPlainText(self.recipe["steps"] or "")
        self.steps.setReadOnly(True)

        edit_btn = QPushButton("Редактировать")
        edit_btn.clicked.connect(self.on_edit)
        delete_btn = QPushButton("Удалить")
        delete_btn.clicked.connect(self.on_delete)
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.reject)

        buttons = QHBoxLayout()
        buttons.addWidget(edit_btn)
        buttons.addWidget(delete_btn)
        buttons.addStretch()
        buttons.addWidget(close_btn)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addWidget(self.photo)
        layout.addWidget(info)
        layout.addWidget(description)
        layout.addWidget(QLabel("Ингредиенты:"))
        layout.addWidget(self.table)
        layout.addWidget(QLabel("Приготовление:"))
        layout.addWidget(self.steps)
        layout.addLayout(buttons)
        self.setLayout(layout)

    def fill_ingredients(self):
        rows = db.get_ingredients(self.recipe_id)
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(row["name"]))
            self.table.setItem(i, 1, QTableWidgetItem(row["amount"] or ""))

    def on_edit(self):
        self.action = "edit"
        self.accept()

    def on_delete(self):
        answer = QMessageBox.question(
            self, "Удаление", "Удалить рецепт «" + self.recipe["title"] + "»?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            db.delete_recipe(self.recipe_id)
            self.action = "delete"
            self.accept()
