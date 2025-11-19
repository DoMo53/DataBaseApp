from PyQt5.QtWidgets import *
from table_clients import TableClients
from table_orders import TableOrders
from table_cities import TableCities
from table_tours import TableTours
from table_countries import TableCountries
from table_workers import TableWorkers
from table_end_workers import TableEndWorkers
from table_end_tours import TableEndTours
from table_end_clients import TableEndClients


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Учет путевок в туристическом агенстве")
        self.setGeometry(100, 100, 800, 800)
        self.UiComponents()
        self.show()

    def UiComponents(self):
        # Таблица Итоги по Сотрудникам
        button_end_workers = QPushButton("ИТОГИ ПО СОТРУДНИКАМ", self)
        button_end_workers.setGeometry(250, 150, 180, 100)
        button_end_workers.clicked.connect(self.open_table_end_workers)

        # Таблица Итоги по Турам
        button_end_workers = QPushButton("ИТОГИ ПО ТУРАМ", self)
        button_end_workers.setGeometry(250, 370, 180, 100)
        button_end_workers.clicked.connect(self.open_table_end_tours)

        # Таблица Итоги по Клиентам
        button_end_workers = QPushButton("ИТОГИ ПО КЛИЕНТАМ", self)
        button_end_workers.setGeometry(250, 580, 180, 100)
        button_end_workers.clicked.connect(self.open_table_end_clients)

        #Таблица Клиенты
        button_clients = QPushButton("КЛИЕНТЫ", self)
        button_clients.setGeometry(50, 100, 120, 100)
        button_clients.clicked.connect(self.open_table_clients)

        #Таблица Заказы
        button_orders = QPushButton("ЗАКАЗЫ", self)
        button_orders.setGeometry(50, 210, 120, 100)
        button_orders.clicked.connect(self.open_table_orders)

        # Таблица Туры
        button_tours = QPushButton("ТУРЫ", self)
        button_tours.setGeometry(50, 320, 120, 100)
        button_tours.clicked.connect(self.open_table_tours)

        # Таблица Города
        button_cities = QPushButton("ГОРОДА", self)
        button_cities.setGeometry(50, 430, 120, 100)
        button_cities.clicked.connect(self.open_table_cities)

        # Таблица Страны
        button_countries = QPushButton("СТРАНЫ", self)
        button_countries.setGeometry(50, 540, 120, 100)
        button_countries.clicked.connect(self.open_table_countries)

        # Таблица Сотрудники
        button_workers = QPushButton("СОТРУДНИКИ", self)
        button_workers.setGeometry(50, 650, 120, 100)
        button_workers.clicked.connect(self.open_table_workers)





        #Переменные для окон
        self.table_clients = None
        self.table_orders = None
        self.table_tours = None
        self.table_cities = None
        self.table_countries = None
        self.table_workers = None
        self.table_end_workers = None
        self.table_end_tours = None
        self.table_end_clients = None


    #Открытие окна с таблицей КЛИЕНТЫ
    def open_table_clients(self):
        if self.table_clients is None:
            self.table_clients = TableClients()
        self.table_clients.show()

    # Открытие окна с таблицей ЗАКАЗЫ
    def open_table_orders(self):
        if self.table_orders is None:
            self.table_orders = TableOrders()
        self.table_orders.show()

    # Открытие окна с таблицей ТУРЫ
    def open_table_tours(self):
        if self.table_tours is None:
            self.table_tours = TableTours()
        self.table_tours.show()

    # Открытие окна с таблицей ГОРОДА
    def open_table_cities(self):
        if self.table_cities is None:
            self.table_cities = TableCities()
        self.table_cities.show()

    # Открытие окна с таблицей СТРАНЫ
    def open_table_countries(self):
        if self.table_countries is None:
            self.table_countries = TableCountries()
        self.table_countries.show()

    # Открытие окна с таблицей СОТРУДНИКИ
    def open_table_workers(self):
        if self.table_workers is None:
            self.table_workers = TableWorkers()
        self.table_workers.show()

    # Открытие окна с таблицей ИТОГИ ПО СОТРУДНИКАМ
    def open_table_end_workers(self):
        if self.table_end_workers is None:
            self.table_end_workers = TableEndWorkers()
        self.table_end_workers.show()

    # Открытие окна с таблицей ИТОГИ ПО ТУРАМ
    def open_table_end_tours(self):
        if self.table_end_tours is None:
            self.table_end_tours = TableEndTours()
        self.table_end_tours.show()

    # Открытие окна с таблицей ИТОГИ ПО ТУРАМ
    def open_table_end_clients(self):
        if self.table_end_clients is None:
            self.table_end_clients = TableEndClients()
        self.table_end_clients.show()