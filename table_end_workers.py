import sys
import psycopg2
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QMessageBox, QHeaderView
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class TableEndWorkers(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Итоги по сотрудникам")
        self.setGeometry(100, 100, 1500, 900)  # Размер окна увеличен по высоте

        # Основной layout
        self.layout = QVBoxLayout()

        # Заголовок
        self.totals_label = QLabel("Итоги по сотрудникам")
        self.layout.addWidget(self.totals_label)

        # Установка шрифта
        font = QFont()
        font.setPointSize(30)  # Увеличиваем размер шрифта для всего интерфейса
        self.totals_label.setFont(font)

        # Таблица
        self.totals_table = QTableWidget()
        self.totals_table.setMinimumHeight(200)  # Увеличиваем минимальную высоту таблицы
        self.totals_table.setMinimumWidth(1300)  # Увеличиваем ширину таблицы
        self.totals_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.totals_table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        # Устанавливаем более крупный шрифт для таблицы
        self.totals_table.setFont(font)

        # Настройка авторастяжения столбцов
        self.totals_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.totals_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)

        self.layout.addWidget(self.totals_table)

        # Кнопка обновления
        self.update_totals_button = QPushButton("Обновить итоги по сотрудникам")
        self.update_totals_button.setFont(font)  # Установка шрифта для кнопки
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
            return None

    def load_totals(self):
        """Загрузка итогов по сотрудникам: количество заказов и общая сумма заработка."""
        if not self.connection:
            QMessageBox.warning(self, "Ошибка", "Нет подключения к базе данных.")
            return

        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT 
                    w.id_worker AS employee_id,
                    w.full_name_wr AS employee_name,
                    COUNT(o.id_card) AS total_orders,
                    COALESCE(SUM((o.end_date - o.start_date + 1) * t.daily_price), 0) AS total_earnings
                FROM workers w
                LEFT JOIN orders o ON w.id_worker = o.id_worker
                LEFT JOIN tours t ON o.tour_code = t.tour_code
                GROUP BY w.id_worker, w.full_name_wr
                ORDER BY total_earnings DESC;
            """)
            rows = cursor.fetchall()

            headers = ["ID сотрудника", "ФИО сотрудника", "Количество заказов", "Сумма заработка"]

            # Установка данных в таблицу
            self.totals_table.setRowCount(len(rows))
            self.totals_table.setColumnCount(len(headers))
            self.totals_table.setHorizontalHeaderLabels(headers)

            # Заполнение таблицы
            for row_idx, row in enumerate(rows):
                for col_idx, value in enumerate(row):
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignCenter)  # Выравнивание текста в ячейках
                    self.totals_table.setItem(row_idx, col_idx, item)

            # Автоматически подгоняем размеры колонок под содержимое
            self.totals_table.resizeColumnsToContents()
            self.totals_table.resizeRowsToContents()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить итоги:\n{e}")
            return


if __name__ == "__main__":
    try:
        app = QApplication(sys.argv)
        window = TableEndWorkers()
        window.show()
        sys.exit(app.exec())
    except Exception as ex:
        print(f"Ошибка выполнения программы: {ex}")
