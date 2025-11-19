# Python + Qt Application with PostgreSQL Database

This application is a desktop tool built with **Python** and **Qt** (PyQt) designed to manage data stored in a **PostgreSQL** database.  
It provides a user-friendly graphical interface for uploading data, viewing table records, and managing user information.

---

## 🚀 Features

- **User-friendly GUI** built with Qt  
- **PostgreSQL database integration**
- Upload structured data directly into the database
- Browse and filter stored records
- View and manage users
- Error handling and status notifications
- Modular architecture for easy maintenance
- Cross-platform support (Windows / Linux / macOS)

---

## 🛠️ Technologies Used

- **Python 3.12**
- **Qt (PyQt5)**
- **PostgreSQL**
- **psycopg2**
- **SQLAlchemy** (optional ORM)
- **Docker** (optional)

---

## 📦 Installation

### 1. Clone the repository:
```bash
git clone https://github.com/your-username/your-repo.git
cd your-repo

### 2. Create and activate a virtual environment:
python -m venv venv
source venv/bin/activate       # Linux/Mac
venv\Scripts\activate          # Windows

### 3.Install dependencies:

pip install -r requirements.txt🗄️ Database Setup

### 4.Install PostgreSQL

### 5.Create a database:

CREATE DATABASE your_db_name;


### 6.Update connection settings in the application config file:

host=localhost
port=5432
database=your_db_name
user=your_user
password=your_password


### 7.Apply migrations (if provided) or let the app create tables automatically.
