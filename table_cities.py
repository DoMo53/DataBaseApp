import sys
import psycopg2
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLineEdit, QMessageBox
)


class TableCities(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ГОРОДА")
        self.setGeometry(100, 100, 800, 600)  # Увеличиваем размер окна

        # Основной layout
        self.layout = QVBoxLayout()

        # Таблица для отображения данных
        self.table = QTableWidget()
        self.table.setColumnCount(3)  # Количество столбцов
        self.table.setHorizontalHeaderLabels(["Код города", "Название города", "Страна"])
        self.layout.addWidget(self.table)

        # Поля для ввода данных (увеличиваем их размер)
        self.input_city_name = QLineEdit(self)
        self.input_city_name.setPlaceholderText("Введите название города")
        self.input_city_name.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.input_city_name)

        self.input_city_code = QLineEdit(self)
        self.input_city_code.setPlaceholderText("Введите код города (для удаления или редактирования)")
        self.input_city_code.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.input_city_code)

        self.input_country_code = QLineEdit(self)
        self.input_country_code.setPlaceholderText("Введите код страны")
        self.input_country_code.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.input_country_code)

        self.new_city_name = QLineEdit(self)
        self.new_city_name.setPlaceholderText("Введите новое название города (для редактирования)")
        self.new_city_name.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.new_city_name)

        self.new_country_code = QLineEdit(self)
        self.new_country_code.setPlaceholderText("Введите новый код страны (для редактирования)")
        self.new_country_code.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.new_country_code)

        # Layout для кнопок
        self.button_layout = QHBoxLayout()

        # Кнопка "Добавить"
        self.add_button = QPushButton("Добавить")
        self.add_button.clicked.connect(self.add_record)
        self.button_layout.addWidget(self.add_button)

        # Кнопка "Удалить"
        self.delete_button = QPushButton("Удалить")
        self.delete_button.clicked.connect(self.delete_record)
        self.button_layout.addWidget(self.delete_button)

        # Кнопка "Редактировать"
        self.edit_button = QPushButton("Редактировать")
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
            query = """
                SELECT cities.city_code, cities.city_name, countries.country_name AS country_name
                FROM cities
                JOIN countries ON cities.country_code = countries.country_code
            """
            cursor.execute(query)
            rows = cursor.fetchall()
            headers = ["Код города", "Название города", "Страна"]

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
        """Добавление новой записи в таблицу."""
        try:
            city_name = self.input_city_name.text()
            country_code = self.input_country_code.text()
            if not city_name or not country_code:
                QMessageBox.warning(self, "Ошибка", "Введите название города и код страны!")
                return

            cursor = self.connection.cursor()

            # Проверка на существование страны
            cursor.execute("SELECT * FROM countries WHERE country_code = %s", (country_code,))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Страна с указанным кодом не найдена!")
                return

            # Добавление записи
            cursor.execute("INSERT INTO cities (city_name, country_code) VALUES (%s, %s)",
                           (city_name, country_code))
            self.connection.commit()
            self.load_data()
            self.input_city_name.clear()
            self.input_country_code.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить запись:\n{e}")

    def delete_record(self):
        """Удаление записи по city_code."""
        try:
            city_code = self.input_city_code.text()

            if not city_code:
                QMessageBox.warning(self, "Ошибка", "Введите код города для удаления!")
                return

            cursor = self.connection.cursor()

            # Проверка на существование записи
            cursor.execute("SELECT * FROM cities WHERE city_code = %s", (city_code,))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Город с таким кодом не найден!")
                return

            # Удаление записи
            cursor.execute("DELETE FROM cities WHERE city_code = %s", (city_code,))
            self.connection.commit()
            self.load_data()
            self.input_city_code.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось удалить запись:\n{e}")

    def edit_record(self):
        """Редактирование выбранной записи."""
        try:
            city_code = self.input_city_code.text()
            new_city_name = self.new_city_name.text()
            new_country_code = self.new_country_code.text()

            if not city_code:
                QMessageBox.warning(self, "Ошибка", "Введите код города для редактирования!")
                return

            cursor = self.connection.cursor()

            # Проверка существования записи
            cursor.execute("SELECT * FROM cities WHERE city_code = %s", (city_code,))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Город с таким кодом не найден!")
                return

            # Обновление записи
            if new_city_name:
                cursor.execute("UPDATE cities SET city_name = %s WHERE city_code = %s", (new_city_name, city_code))
            if new_country_code:
                cursor.execute("UPDATE cities SET country_code = %s WHERE city_code = %s", (new_country_code, city_code))

            self.connection.commit()
            self.load_data()
            self.input_city_code.clear()
            self.new_city_name.clear()
            self.new_country_code.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось редактировать запись:\n{e}")

    def closeEvent(self, event):
        """Закрытие подключения к базе данных при выходе."""
        if self.connection:
            self.connection.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TableCities()
    window.show()
    sys.exit(app.exec())
