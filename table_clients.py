import sys
import psycopg2
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLineEdit, QMessageBox, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class TableClients(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("КЛИЕНТЫ")
        self.setGeometry(100, 100, 800, 600)  # Размер окна остаётся прежним

        # Основной layout
        self.layout = QVBoxLayout()

        # Установка шрифта
        font = QFont()
        font.setPointSize(14)  # Увеличиваем размер шрифта

        # Таблица для отображения данных
        self.table = QTableWidget()
        self.table.setFont(font)
        self.table.setRowCount(10)
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(['ID клиента', 'ФИО клиента'])

        # Настроим политику размера, чтобы таблица занимала всё пространство
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # Добавление таблицы в layout
        self.layout.addWidget(self.table)

        # Поля для ввода данных (увеличиваем их размер)
        self.input_name = QLineEdit(self)
        self.input_name.setPlaceholderText("Введите полное имя клиента")
        self.input_name.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.input_name.setFont(font)  # Применяем шрифт к полям ввода
        self.layout.addWidget(self.input_name)

        self.input_id = QLineEdit(self)
        self.input_id.setPlaceholderText("Введите ID клиента (для удаления или редактирования)")
        self.input_id.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.input_id.setFont(font)  # Применяем шрифт
        self.layout.addWidget(self.input_id)

        self.new_name = QLineEdit(self)
        self.new_name.setPlaceholderText("Введите новое имя клиента (для редактирования)")
        self.new_name.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.new_name.setFont(font)  # Применяем шрифт
        self.layout.addWidget(self.new_name)

        # Layout для кнопок
        self.button_layout = QHBoxLayout()

        # Кнопка "Добавить"
        self.add_button = QPushButton("Добавить")
        self.add_button.setFont(font)  # Применяем шрифт к кнопке
        self.add_button.clicked.connect(self.add_record)
        self.button_layout.addWidget(self.add_button)

        # Кнопка "Удалить"
        self.delete_button = QPushButton("Удалить")
        self.delete_button.setFont(font)  # Применяем шрифт к кнопке
        self.delete_button.clicked.connect(self.delete_record)
        self.button_layout.addWidget(self.delete_button)

        # Кнопка "Редактировать"
        self.edit_button = QPushButton("Редактировать")
        self.edit_button.setFont(font)  # Применяем шрифт к кнопке
        self.edit_button.clicked.connect(self.edit_record)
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
            cursor.execute("SELECT * FROM clients")
            rows = cursor.fetchall()
            headers = ['ID клиента', 'ФИО клиента']  # Переведенные заголовки

            # Установка количества строк и столбцов
            self.table.setRowCount(len(rows))
            self.table.setColumnCount(len(headers))
            self.table.setHorizontalHeaderLabels(headers)

            # Заполнение таблицы данными
            for row_idx, row in enumerate(rows):
                for col_idx, value in enumerate(row):
                    self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить данные:\n{e}")

    def add_record(self):
        """Добавление нового клиента."""
        try:
            name = self.input_name.text()
            if not name:
                QMessageBox.warning(self, "Ошибка", "Поле имени клиента пустое!")
                return

            cursor = self.connection.cursor()

            # Добавление записи
            cursor.execute("INSERT INTO clients (full_name_cl) VALUES (%s)", (name,))
            self.connection.commit()
            self.load_data()
            self.input_name.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить запись:\n{e}")

    def delete_record(self):
        """Удаление клиента по ID."""
        try:
            client_id = self.input_id.text()

            if not client_id:
                QMessageBox.warning(self, "Ошибка", "Введите ID клиента для удаления!")
                return

            cursor = self.connection.cursor()

            # Проверка на существование записи
            cursor.execute("SELECT * FROM clients WHERE id_client = %s", (client_id,))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Клиент с таким ID не найден!")
                return

            # Удаление записи
            cursor.execute("DELETE FROM clients WHERE id_client = %s", (client_id,))
            self.connection.commit()
            self.load_data()
            self.input_id.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось удалить запись:\n{e}")

    def edit_record(self):
        """Редактирование имени клиента."""
        try:
            client_id = self.input_id.text()
            new_name = self.new_name.text()

            if not client_id or not new_name:
                QMessageBox.warning(self, "Ошибка", "Введите ID клиента и новое имя для редактирования!")
                return

            cursor = self.connection.cursor()

            # Проверка существования записи
            cursor.execute("SELECT * FROM clients WHERE id_client = %s", (client_id,))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Клиент с таким ID не найден!")
                return

            # Обновление записи
            cursor.execute("UPDATE clients SET full_name_cl = %s WHERE id_client = %s", (new_name, client_id))
            self.connection.commit()
            self.load_data()
            self.input_id.clear()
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
    window = TableClients()
    window.show()
    sys.exit(app.exec())

