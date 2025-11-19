import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QTableWidget,
    QTableWidgetItem, QDialog, QLabel, QLineEdit, QComboBox, QDateEdit, QHBoxLayout
)
from PyQt5.QtCore import Qt
import psycopg2


class TableOrders(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Управление заказами")
        self.setGeometry(300, 200, 800, 600)

        self.conn = psycopg2.connect(
            dbname="postgres",
            user="mydbtest",
            password="wdnnt123",
            host="95.163.152.202",
            port="5432"
        )
        self.cursor = self.conn.cursor()

        self.client_combo = QComboBox(self)
        self.load_clients()

        self.open_orders_btn = QPushButton("Открыть заказы", self)
        self.open_orders_btn.clicked.connect(self.load_orders)

        self.table = QTableWidget(self)
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Номер заказа", "Дата начала", "Дата окончания", "Тур", "Сотрудник"]
        )

        self.add_order_btn = QPushButton("Добавить заказ", self)
        self.add_order_btn.clicked.connect(self.add_order)

        self.edit_order_btn = QPushButton("Редактировать заказ", self)
        self.edit_order_btn.clicked.connect(self.edit_order)

        self.delete_order_btn = QPushButton("Удалить заказ", self)
        self.delete_order_btn.clicked.connect(self.delete_order)

        layout = QVBoxLayout()
        layout.addWidget(self.client_combo)
        layout.addWidget(self.open_orders_btn)
        layout.addWidget(self.table)
        layout.addWidget(self.add_order_btn)
        layout.addWidget(self.edit_order_btn)
        layout.addWidget(self.delete_order_btn)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def load_clients(self):
        self.cursor.execute("SELECT id_client, full_name_cl FROM clients")
        clients = self.cursor.fetchall()
        for client in clients:
            self.client_combo.addItem(f"{client[1]} ({client[0]})", client[0])

    def load_orders(self):
        client_id = self.client_combo.currentData()
        self.cursor.execute(
            """
            SELECT o.id_card, o.start_date, o.end_date, t.tour_name, w.full_name_wr
            FROM orders o
            JOIN tours t ON o.tour_code = t.tour_code
            JOIN workers w ON o.id_worker = w.id_worker
            WHERE o.id_client = %s
            """,
            (client_id,),
        )
        orders = self.cursor.fetchall()
        self.table.setRowCount(len(orders))
        for row, order in enumerate(orders):
            for col, data in enumerate(order):
                self.table.setItem(row, col, QTableWidgetItem(str(data)))

    def add_order(self):
        dialog = OrderDialog(self.conn, None)
        if dialog.exec_():
            self.load_orders()

    def edit_order(self):
        selected_row = self.table.currentRow()
        if selected_row == -1:
            return
        order_id = self.table.item(selected_row, 0).text()
        dialog = OrderDialog(self.conn, order_id)
        if dialog.exec_():
            self.load_orders()

    def delete_order(self):
        selected_row = self.table.currentRow()
        if selected_row == -1:
            return
        order_id = self.table.item(selected_row, 0).text()
        self.cursor.execute("DELETE FROM orders WHERE id_card = %s", (order_id,))
        self.conn.commit()
        self.load_orders()


class OrderDialog(QDialog):
    def __init__(self, conn, order_id=None):
        super().__init__()
        self.conn = conn
        self.cursor = conn.cursor()
        self.order_id = order_id

        self.setWindowTitle("Добавить заказ" if order_id is None else "Редактировать заказ")
        self.setGeometry(400, 300, 400, 300)

        self.start_date_edit = QDateEdit(self)
        self.end_date_edit = QDateEdit(self)
        self.client_combo = QComboBox(self)
        self.tour_combo = QComboBox(self)
        self.worker_combo = QComboBox(self)

        self.load_clients()
        self.load_tours()
        self.load_workers()

        save_btn = QPushButton("Сохранить" if order_id is None else "Сохранить изменения", self)
        save_btn.clicked.connect(self.save_order)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Дата начала"))
        layout.addWidget(self.start_date_edit)
        layout.addWidget(QLabel("Дата окончания"))
        layout.addWidget(self.end_date_edit)
        layout.addWidget(QLabel("Клиент"))
        layout.addWidget(self.client_combo)
        layout.addWidget(QLabel("Тур"))
        layout.addWidget(self.tour_combo)
        layout.addWidget(QLabel("Работник"))
        layout.addWidget(self.worker_combo)
        layout.addWidget(save_btn)
        self.setLayout(layout)

        if order_id:
            self.load_order_details()

    def load_clients(self):
        self.cursor.execute("SELECT id_client, full_name_cl FROM clients")
        clients = self.cursor.fetchall()
        for client in clients:
            self.client_combo.addItem(f"{client[1]} ({client[0]})", client[0])

    def load_tours(self):
        self.cursor.execute("SELECT tour_code, tour_name FROM tours")
        tours = self.cursor.fetchall()
        for tour in tours:
            self.tour_combo.addItem(f"{tour[1]} ({tour[0]})", tour[0])

    def load_workers(self):
        self.cursor.execute("SELECT id_worker, full_name_wr FROM workers")
        workers = self.cursor.fetchall()
        for worker in workers:
            self.worker_combo.addItem(f"{worker[1]} ({worker[0]})", worker[0])

    def load_order_details(self):
        self.cursor.execute(
            """
            SELECT start_date, end_date, id_client, tour_code, id_worker
            FROM orders WHERE id_card = %s
            """,
            (self.order_id,),
        )
        order = self.cursor.fetchone()
        self.start_date_edit.setDate(order[0])
        self.end_date_edit.setDate(order[1])
        self.client_combo.setCurrentIndex(self.client_combo.findData(order[2]))
        self.tour_combo.setCurrentIndex(self.tour_combo.findData(order[3]))
        self.worker_combo.setCurrentIndex(self.worker_combo.findData(order[4]))

    def save_order(self):
        start_date = self.start_date_edit.date().toPyDate()
        end_date = self.end_date_edit.date().toPyDate()
        client_id = self.client_combo.currentData()
        tour_code = self.tour_combo.currentData()
        worker_id = self.worker_combo.currentData()

        if self.order_id is None:
            self.cursor.execute(
                """
                INSERT INTO orders (start_date, end_date, id_client, tour_code, id_worker)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (start_date, end_date, client_id, tour_code, worker_id),
            )
        else:
            self.cursor.execute(
                """
                UPDATE orders SET start_date = %s, end_date = %s, id_client = %s, 
                tour_code = %s, id_worker = %s WHERE id_card = %s
                """,
                (start_date, end_date, client_id, tour_code, worker_id, self.order_id),
            )
        self.conn.commit()
        self.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TableOrders()
    window.show()
    sys.exit(app.exec_())
