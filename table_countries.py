import sys
import psycopg2
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLineEdit, QMessageBox, QScrollArea, QGroupBox
)
from PyQt5.QtCore import Qt


class TableCountries(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("СТРАНЫ")
        self.setGeometry(100, 100, 600, 600)

        # Основной layout
        self.layout = QVBoxLayout()

        # Группа с таблицей и скроллом
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.group_box = QGroupBox("Данные из таблицы")
        self.table_layout = QVBoxLayout(self.group_box)

        # Таблица для отображения данных
        self.table = QTableWidget()
        self.table.setMinimumHeight(300)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)  # Запрет редактирования внутри таблицы
        self.table_layout.addWidget(self.table)

        self.scroll_area.setWidget(self.group_box)
        self.layout.addWidget(self.scroll_area)

        # Поля для ввода данных
        self.input_field = QLineEdit(self)
        self.input_field.setPlaceholderText("Введите название или код страны")
        self.input_field.setMinimumHeight(30)
        self.layout.addWidget(self.input_field)

        self.edit_code = QLineEdit(self)
        self.edit_code.setPlaceholderText("Введите старый код страны (для редактирования)")
        self.edit_code.setMinimumHeight(30)
        self.layout.addWidget(self.edit_code)

        self.edit_name = QLineEdit(self)
        self.edit_name.setPlaceholderText("Введите старое название страны (для редактирования)")
        self.edit_name.setMinimumHeight(30)
        self.layout.addWidget(self.edit_name)

        self.new_name = QLineEdit(self)
        self.new_name.setPlaceholderText("Введите новое название страны")
        self.new_name.setMinimumHeight(30)
        self.layout.addWidget(self.new_name)

        # Layout для кнопок
        self.button_layout = QHBoxLayout()

        # Кнопка "Добавить"
        self.add_button = QPushButton("Добавить")
        self.add_button.clicked.connect(self.add_record)
        self.add_button.setMinimumHeight(40)
        self.button_layout.addWidget(self.add_button)

        # Кнопка "Удалить"
        self.delete_button = QPushButton("Удалить")
        self.delete_button.clicked.connect(self.delete_record)
        self.delete_button.setMinimumHeight(40)
        self.button_layout.addWidget(self.delete_button)

        # Кнопка "Редактировать"
        self.edit_button = QPushButton("Редактировать")
        self.edit_button.clicked.connect(self.edit_record)
        self.edit_button.setMinimumHeight(40)
        self.button_layout.addWidget(self.edit_button)

        # Добавляем кнопки в основной layout
        self.layout.addLayout(self.button_layout)

        # Установка основного layout
        self.setLayout(self.layout)

        # Подключение к базе данных и загрузка данных
        self.connection = self.connect_to_database()
        if self.connection:
            self.load_data()

    def connect_to_database(self):
        """Подключение к базе данных PostgreSQL."""
        try:
            connection = psycopg2.connect(
                dbname="postgres",
                user="mydbtest",
                password="wdnnt123",
                host="95.163.152.202",
                port="5432"
            )
            return connection
        except Exception as e:
            QMessageBox.critical(self, "Ошибка подключения", f"Не удалось подключиться к базе данных:\n{e}")
            self.close()
            return None

    def load_data(self):
        """Загрузка данных из таблицы базы данных в QTableWidget."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM countries")
            rows = cursor.fetchall()
            headers = [desc[0] for desc in cursor.description]

            # Преобразование заголовков на русский язык
            russian_headers = {
                'country_code': 'Код страны',
                'country_name': 'Название страны'
            }

            # Заменяем заголовки
            for i in range(len(headers)):
                if headers[i] in russian_headers:
                    headers[i] = russian_headers[headers[i]]

            self.table.setRowCount(len(rows))
            self.table.setColumnCount(len(headers))
            self.table.setHorizontalHeaderLabels(headers)

            for row_idx, row in enumerate(rows):
                for col_idx, value in enumerate(row):
                    self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить данные:\n{e}")

    def add_record(self):
        """Добавление новой страны."""
        try:
            country_name = self.input_field.text().strip()

            if not country_name:
                QMessageBox.warning(self, "Ошибка", "Название страны не может быть пустым!")
                return

            cursor = self.connection.cursor()

            # Проверка существования страны
            cursor.execute("SELECT * FROM countries WHERE country_name = %s", (country_name,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Такая страна уже существует!")
                return

            # Добавление страны
            cursor.execute("INSERT INTO countries (country_name) VALUES (%s)", (country_name,))
            self.connection.commit()
            self.load_data()
            self.input_field.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить запись:\n{e}")

    def delete_record(self):
        """Удаление страны по country_code или country_name."""
        try:
            input_value = self.input_field.text().strip()

            if not input_value:
                QMessageBox.warning(self, "Ошибка", "Введите код или название страны для удаления!")
                return

            cursor = self.connection.cursor()

            # Определение типа ввода (число или текст)
            if input_value.isdigit():
                cursor.execute("DELETE FROM countries WHERE country_code = %s", (int(input_value),))
            else:
                cursor.execute("DELETE FROM countries WHERE country_name = %s", (input_value,))

            if cursor.rowcount == 0:
                QMessageBox.warning(self, "Ошибка", "Страна не найдена!")
                return

            self.connection.commit()
            self.load_data()
            self.input_field.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось удалить запись:\n{e}")

    def edit_record(self):
        """Редактирование страны по country_code и country_name."""
        try:
            country_code = self.edit_code.text().strip()
            old_name = self.edit_name.text().strip()
            new_name = self.new_name.text().strip()

            if not country_code or not old_name or not new_name:
                QMessageBox.warning(self, "Ошибка", "Все поля обязательны для редактирования!")
                return

            cursor = self.connection.cursor()

            # Проверка существования страны
            cursor.execute("SELECT * FROM countries WHERE country_code = %s AND country_name = %s",
                           (country_code, old_name))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Страна с указанными данными не найдена!")
                return

            # Редактирование страны
            cursor.execute("UPDATE countries SET country_name = %s WHERE country_code = %s", (new_name, country_code))
            self.connection.commit()
            self.load_data()
            self.edit_code.clear()
            self.edit_name.clear()
            self.new_name.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось редактировать запись:\n{e}")

    def closeEvent(self, event):
        """Закрытие подключения к базе данных при выходе."""
        if self.connection:
            self.connection.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TableCountries()
    window.show()
    sys.exit(app.exec())
