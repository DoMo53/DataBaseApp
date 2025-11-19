import sys
import psycopg2
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QHeaderView


class TableEndTours(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Итоги по турам")
        self.setGeometry(100, 100, 1400, 900)  # Размер окна увеличен по высоте

        # Основной layout
        self.layout = QVBoxLayout()

        # Заголовок для итогов по турам
        self.totals_label = QLabel("Итоги по турам (Количество заказов по каждому туру)")
        self.layout.addWidget(self.totals_label)

        # Таблица для итогов по турам
        self.totals_table = QTableWidget()
        self.totals_table.setMinimumHeight(400)  # Увеличиваем минимальную высоту таблицы
        self.totals_table.setMinimumWidth(1300)  # Увеличиваем ширину таблицы
        self.totals_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.totals_table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        self.totals_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.totals_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)

        # Устанавливаем более крупный шрифт
        font = QFont()
        font.setPointSize(30)
        self.totals_table.setFont(font)

        self.layout.addWidget(self.totals_table)

        # Кнопка обновления для итогов по турам
        self.update_totals_button = QPushButton("Обновить итоги по турам")
        self.update_totals_button.clicked.connect(self.load_totals)
        self.layout.addWidget(self.update_totals_button)

        self.setLayout(self.layout)

        # Подключение к базе данных
        self.connection = self.connect_to_database()
        if self.connection:
            self.load_totals()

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

    def load_totals(self):
        """Загрузка итогов по турам: сколько заказов сделано по каждому туру."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT t.tour_code, t.tour_name, COUNT(o.id_card) AS total_orders
                FROM tours t
                LEFT JOIN orders o ON t.tour_code = o.tour_code
                GROUP BY t.tour_code, t.tour_name
                ORDER BY total_orders DESC
            """)
            rows = cursor.fetchall()

            headers = ["ID тура", "Название тура", "Количество заказов"]

            # Установка данных в таблицу
            self.totals_table.setRowCount(len(rows))
            self.totals_table.setColumnCount(len(headers))
            self.totals_table.setHorizontalHeaderLabels(headers)

            for row_idx, row in enumerate(rows):
                for col_idx, value in enumerate(row):
                    self.totals_table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить итоги:\n{e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TableEndTours()
    window.show()
    sys.exit(app.exec())
