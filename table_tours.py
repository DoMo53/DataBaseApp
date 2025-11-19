import sys
import psycopg2
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLineEdit, QMessageBox
)


class TableTours(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ТУРЫ")
        self.setGeometry(100, 100, 900, 600)

        # Основной layout
        self.layout = QVBoxLayout()

        # Таблица для отображения данных
        self.table = QTableWidget()
        self.layout.addWidget(self.table)

        # Поля для ввода данных (увеличиваем их размер)
        self.input_tour_name = QLineEdit(self)
        self.input_tour_name.setPlaceholderText("Введите название тура")
        self.input_tour_name.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.input_tour_name)

        self.input_tour_code = QLineEdit(self)
        self.input_tour_code.setPlaceholderText("Введите код тура (для удаления или редактирования)")
        self.input_tour_code.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.input_tour_code)

        self.input_city_code = QLineEdit(self)
        self.input_city_code.setPlaceholderText("Введите код города")
        self.input_city_code.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.input_city_code)

        self.input_daily_price = QLineEdit(self)
        self.input_daily_price.setPlaceholderText("Введите цену за день")
        self.input_daily_price.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.input_daily_price)

        self.new_tour_name = QLineEdit(self)
        self.new_tour_name.setPlaceholderText("Введите новое название тура (для редактирования)")
        self.new_tour_name.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.new_tour_name)

        self.new_city_code = QLineEdit(self)
        self.new_city_code.setPlaceholderText("Введите новый код города (для редактирования)")
        self.new_city_code.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.new_city_code)

        self.new_daily_price = QLineEdit(self)
        self.new_daily_price.setPlaceholderText("Введите новую цену за день (для редактирования)")
        self.new_daily_price.setFixedHeight(40)  # Увеличиваем высоту поля ввода
        self.layout.addWidget(self.new_daily_price)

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
            if not hasattr(self, 'connection') or self.connection is None or self.connection.closed:
                self.connection = psycopg2.connect(
                    dbname="postgres",
                    user="mydbtest",
                    password="wdnnt123",
                    host="95.163.152.202",
                    port="5432"
                )
            return self.connection
        except Exception as e:
            QMessageBox.critical(self, "Ошибка подключения", f"Не удалось подключиться к базе данных:\n{e}")
            return None

    def load_data(self):
        """Загрузка данных из таблицы базы данных в QTableWidget."""
        try:
            connection = self.connect_to_database()
            if connection is None or connection.closed:
                raise Exception("Соединение с базой данных закрыто")

            cursor = connection.cursor()
            query = """
                SELECT tours.tour_code, tours.tour_name, cities.city_name, tours.daily_price
                FROM tours
                JOIN cities ON tours.city_code = cities.city_code
            """
            cursor.execute(query)
            rows = cursor.fetchall()
            headers = ["Код тура", "Название тура", "Город", "Цена за день"]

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
        """Добавление нового тура."""
        try:
            connection = self.connect_to_database()
            if connection is None or connection.closed:
                raise Exception("Соединение с базой данных закрыто")

            tour_name = self.input_tour_name.text()
            city_code = self.input_city_code.text()
            daily_price = self.input_daily_price.text()

            if not tour_name or not city_code or not daily_price:
                QMessageBox.warning(self, "Ошибка", "Все поля обязательны для заполнения!")
                return

            cursor = connection.cursor()

            # Проверка существования города
            cursor.execute("SELECT * FROM cities WHERE city_code = %s", (city_code,))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Город с указанным кодом не найден!")
                return

            # Добавление записи
            cursor.execute(
                "INSERT INTO tours (tour_name, city_code, daily_price) VALUES (%s, %s, %s)",
                (tour_name, city_code, daily_price)
            )
            connection.commit()
            self.load_data()
            self.input_tour_name.clear()
            self.input_city_code.clear()
            self.input_daily_price.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить запись:\n{e}")

    def delete_record(self):
        """Удаление тура по коду."""
        try:
            connection = self.connect_to_database()
            if connection is None or connection.closed:
                raise Exception("Соединение с базой данных закрыто")

            tour_code = self.input_tour_code.text()

            if not tour_code:
                QMessageBox.warning(self, "Ошибка", "Введите код тура для удаления!")
                return

            cursor = connection.cursor()

            # Проверка существования записи
            cursor.execute("SELECT * FROM tours WHERE tour_code = %s", (tour_code,))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Тур с таким кодом не найден!")
                return

            # Удаление записи
            cursor.execute("DELETE FROM tours WHERE tour_code = %s", (tour_code,))
            connection.commit()
            self.load_data()
            self.input_tour_code.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось удалить запись:\n{e}")

    def edit_record(self):
        """Редактирование тура."""
        try:
            connection = self.connect_to_database()
            if connection is None or connection.closed:
                raise Exception("Соединение с базой данных закрыто")

            tour_code = self.input_tour_code.text()
            new_tour_name = self.new_tour_name.text()
            new_city_code = self.new_city_code.text()
            new_daily_price = self.new_daily_price.text()

            if not tour_code:
                QMessageBox.warning(self, "Ошибка", "Введите код тура для редактирования!")
                return

            cursor = connection.cursor()

            # Проверка существования записи
            cursor.execute("SELECT * FROM tours WHERE tour_code = %s", (tour_code,))
            if not cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Тур с таким кодом не найден!")
                return

            # Обновление записи
            if new_tour_name:
                cursor.execute("UPDATE tours SET tour_name = %s WHERE tour_code = %s", (new_tour_name, tour_code))
            if new_city_code:
                cursor.execute("UPDATE tours SET city_code = %s WHERE tour_code = %s", (new_city_code, tour_code))
            if new_daily_price:
                cursor.execute("UPDATE tours SET daily_price = %s WHERE tour_code = %s", (new_daily_price, tour_code))

            connection.commit()
            self.load_data()
            self.input_tour_code.clear()
            self.new_tour_name.clear()
            self.new_city_code.clear()
            self.new_daily_price.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось редактировать запись:\n{e}")

    def closeEvent(self, event):
        """Закрытие подключения к базе данных при выходе."""
        if hasattr(self, 'connection') and self.connection and not self.connection.closed:
            self.connection.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TableTours()
    window.show()
    sys.exit(app.exec())
