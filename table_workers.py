import sys
import psycopg2
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLineEdit, QMessageBox, QScrollArea, QGroupBox
)


class TableWorkers(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("СОТРУДНИКИ")
        self.setGeometry(100, 100, 800, 600)

        # Основной layout
        self.layout = QVBoxLayout()

        # Группа с таблицей и скроллом
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.group_box = QGroupBox("Данные сотрудников")
        self.table_layout = QVBoxLayout(self.group_box)

        # Таблица для отображения данных
        self.table = QTableWidget()
        self.table.setMinimumHeight(300)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)  # Запрет редактирования в таблице
        self.table_layout.addWidget(self.table)

        self.scroll_area.setWidget(self.group_box)
        self.layout.addWidget(self.scroll_area)

        # Поля для ввода данных
        self.input_name = QLineEdit(self)
        self.input_name.setPlaceholderText("Введите полное имя сотрудника")
        self.input_name.setMinimumHeight(30)
        self.layout.addWidget(self.input_name)

        self.input_id = QLineEdit(self)
        self.input_id.setPlaceholderText("Введите ID сотрудника (для удаления или редактирования)")
        self.input_id.setMinimumHeight(30)
        self.layout.addWidget(self.input_id)

        self.new_name = QLineEdit(self)
        self.new_name.setPlaceholderText("Введите новое имя сотрудника (для редактирования)")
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
            cursor.execute("SELECT * FROM workers")  # Замените `workers` на вашу таблицу
            rows = cursor.fetchall()
            headers = ['ID сотрудника', 'ФИО сотрудника']  # Переведенные заголовки

            self.table.setRowCount(len(rows))
            self.table.setColumnCount(len(headers))
            self.table.setHorizontalHeaderLabels(headers)

            for row_idx, row in enumerate(rows):
                for col_idx, value in enumerate(row):
                    self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить данные:\n{e}")

    def add_record(self):
        """Добавление новой записи в таблицу."""
        try:
            new_name = self.input_name.text()
            if not new_name:
                QMessageBox.warning(self, "Ошибка", "Поле имени сотрудника пустое!")
                return

            cursor = self.connection.cursor()
            cursor.execute("INSERT INTO workers (full_name_wr) VALUES (%s)", (new_name,))
            self.connection.commit()
            self.load_data()
            self.input_name.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить запись:\n{e}")

    def delete_record(self):
        """Удаление записи по ID."""
        try:
            worker_id = self.input_id.text()

            if not worker_id:
                QMessageBox.warning(self, "Ошибка", "Введите ID сотрудника для удаления!")
                return

            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM workers WHERE id_worker = %s", (worker_id,))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Сотрудник с таким ID не найден!")
                return

            cursor.execute("DELETE FROM workers WHERE id_worker = %s", (worker_id,))
            self.connection.commit()
            self.load_data()
            self.input_id.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось удалить запись:\n{e}")

    def edit_record(self):
        """Редактирование выбранной записи."""
        try:
            worker_id = self.input_id.text()
            new_name = self.new_name.text()

            if not worker_id or not new_name:
                QMessageBox.warning(self, "Ошибка", "Введите ID и новое имя сотрудника для редактирования!")
                return

            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM workers WHERE id_worker = %s", (worker_id,))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Сотрудник с таким ID не найден!")
                return

            cursor.execute("UPDATE workers SET full_name_wr = %s WHERE id_worker = %s", (new_name, worker_id))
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
    window = TableWorkers()
    window.show()
    sys.exit(app.exec())
