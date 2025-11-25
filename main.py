import sys
import sqlite3
import csv
from datetime import date, datetime, timedelta

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QStackedWidget, QMessageBox, QFrame, QTabWidget,
    QTableWidget, QTableWidgetItem, QHeaderView, QDateEdit, QFileDialog,
    QComboBox, QSpinBox, QDialog, QFormLayout, QDialogButtonBox, QTimeEdit,
    QCheckBox, QTextEdit, QGroupBox, QScrollArea
)
from PyQt6.QtCore import Qt, QTime, QTimer
from PyQt6.QtGui import QFont, QPalette, QColor

STYLESHEET = """
* { 
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; 
    color: #2D3748;
    font-size: 14px;
}
QMainWindow, QWidget {
    background-color: #F7FAFC;
}
QFrame#Card {
    background: white;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}
QFrame#MetricCard {
    background: white;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}
QLabel#MainTitle { 
    font-size: 32px; 
    font-weight: 700; 
    color: #1A202C;
    margin-bottom: 8px;
}
QLabel#Subtitle { 
    font-size: 16px; 
    color: #718096; 
    margin-bottom: 4px;
}
QLabel#CardTitle { 
    font-size: 20px; 
    font-weight: 600; 
    color: #2D3748;
    margin-bottom: 20px;
}
QLabel#SectionTitle {
    font-size: 18px;
    font-weight: 600;
    color: #2D3748;
    margin-bottom: 16px;
}
QLabel#MetricValue {
    font-size: 28px;
    font-weight: 700;
    color: #2D3748;
}
QLabel#MetricLabel {
    font-size: 14px;
    color: #718096;
    font-weight: 500;
}
QLineEdit, QDateEdit, QTimeEdit, QComboBox, QSpinBox, QTextEdit {
    background: white;
    border: 2px solid #E2E8F0;
    border-radius: 8px;
    padding: 12px 16px;
    min-height: 20px;
    color: #2D3748;
    font-size: 14px;
    font-weight: 500;
    selection-background-color: #4299E1;
}
QLineEdit:focus, QDateEdit:focus, QTimeEdit:focus, QTextEdit:focus { 
    border: 2px solid #4299E1;
    outline: none;
}
QLineEdit::placeholder, QTextEdit::placeholder {
    color: #A0AEC0;
    font-weight: normal;
}
QPushButton {
    background: #4299E1;
    color: white;
    border-radius: 8px;
    padding: 14px 24px;
    font-weight: 600;
    font-size: 14px;
    border: none;
    min-height: 20px;
}
QPushButton:hover { 
    background: #3182CE;
}
QPushButton:pressed {
    background: #2B6CB0;
}
QPushButton#Secondary {
    background: white;
    color: #4299E1;
    border: 2px solid #4299E1;
}
QPushButton#Secondary:hover { 
    background: #EBF8FF;
}
QPushButton#Success {
    background: #48BB78;
    color: white;
}
QPushButton#Success:hover {
    background: #38A169;
}
QPushButton#Danger {
    background: #F56565;
    color: white;
}
QPushButton#Danger:hover {
    background: #E53E3E;
}
QPushButton#Warning {
    background: #ED8936;
    color: white;
}
QPushButton#Text {
    background: transparent;
    color: #4299E1;
    border: none;
    padding: 8px 12px;
    font-weight: 500;
}
QTabWidget::pane {
    border: none;
    background: transparent;
}
QTabWidget::tab-bar {
    alignment: left;
    border-bottom: 2px solid #E2E8F0;
}
QTabBar::tab {
    background: transparent;
    color: #718096;
    padding: 16px 24px;
    margin-right: 4px;
    border-radius: 8px 8px 0 0;
    font-weight: 500;
    font-size: 14px;
    border: none;
    min-width: 120px;
}
QTabBar::tab:selected {
    background: white;
    color: #4299E1;
    font-weight: 600;
    border-bottom: 2px solid #4299E1;
}
QTabBar::tab:hover:!selected {
    background: #F7FAFC;
    color: #4A5568;
}
QTableWidget {
    background: white;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    gridline-color: #EDF2F7;
    font-size: 14px;
    font-weight: 500;
    selection-background-color: #EBF8FF;
}
QHeaderView::section {
    background: #F7FAFC;
    color: #4A5568;
    padding: 16px;
    font-weight: 600;
    border: none;
    font-size: 13px;
    border-bottom: 2px solid #E2E8F0;
}
QTableWidget::item { 
    padding: 16px;
    border-bottom: 1px solid #EDF2F7;
    color: #4A5568;
}
QTableWidget::item:selected { 
    background: #EBF8FF; 
    color: #2D3748;
}
QGroupBox {
    font-weight: 600;
    border: 2px solid #E2E8F0;
    border-radius: 12px;
    margin-top: 20px;
    padding-top: 24px;
    background: white;
    color: #2D3748;
    font-size: 16px;
    padding-bottom: 20px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 20px;
    padding: 0 16px 0 16px;
    color: #2D3748;
    background: white;
}
QScrollArea {
    border: none;
    background: transparent;
}
QScrollBar:vertical {
    border: none;
    background: #F7FAFC;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #CBD5E0;
    border-radius: 5px;
    min-height: 20px;
}
QScrollBar::handle:vertical:hover {
    background: #A0AEC0;
}
"""


class MetricCard(QFrame):
    def __init__(self, title, value, subtitle="", color="#4299E1"):
        super().__init__()
        self.setObjectName("MetricCard")
        self.setFixedHeight(140)
        self.setFixedWidth(200)

        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(0, 0, 0, 0)

        # Value
        self.value_label = QLabel(str(value))
        self.value_label.setObjectName("MetricValue")
        self.value_label.setStyleSheet(f"color: {color};")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Title
        self.title_label = QLabel(title)
        self.title_label.setObjectName("MetricLabel")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Optional subtitle
        if subtitle:
            self.subtitle_label = QLabel(subtitle)
            self.subtitle_label.setObjectName("MetricLabel")
            self.subtitle_label.setStyleSheet("font-size: 12px; color: #A0AEC0;")
            self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(self.subtitle_label)

        layout.addWidget(self.value_label)
        layout.addWidget(self.title_label)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Add top border with accent color
        self.setStyleSheet(f"""
            QFrame#MetricCard {{
                background: white;
                border: 1px solid #E2E8F0;
                border-top: 4px solid {color};
                border-radius: 12px;
                padding: 20px;
            }}
        """)

        self.setLayout(layout)


class Database:
    def __init__(self, db_name='fitness_beauty_v1.db'):
        self.db_name = db_name
        self.init_database()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_database(self):
        conn = self.get_connection()
        c = conn.cursor()

        # Users table
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT,
            full_name TEXT,
            phone TEXT,
            email TEXT,
            created_date DATE
        )''')

        # Clients table with membership info
        c.execute('''CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            membership_type TEXT,
            membership_start DATE,
            membership_end DATE,
            visits_total INTEGER DEFAULT 0,
            visits_remaining INTEGER DEFAULT 0,
            membership_status TEXT DEFAULT 'active',
            goals TEXT,
            restrictions TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )''')

        # Group classes
        c.execute('''CREATE TABLE IF NOT EXISTS group_classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            trainer_id INTEGER,
            hall TEXT,
            date_time DATETIME,
            duration INTEGER,
            max_participants INTEGER,
            current_participants INTEGER DEFAULT 0,
            price REAL DEFAULT 0,
            status TEXT DEFAULT 'scheduled',
            FOREIGN KEY(trainer_id) REFERENCES users(id)
        )''')

        # Personal training sessions
        c.execute('''CREATE TABLE IF NOT EXISTS personal_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            trainer_id INTEGER,
            date_time DATETIME,
            duration INTEGER,
            status TEXT DEFAULT 'scheduled',
            notes TEXT,
            FOREIGN KEY(client_id) REFERENCES clients(id),
            FOREIGN KEY(trainer_id) REFERENCES users(id)
        )''')

        # Class registrations
        c.execute('''CREATE TABLE IF NOT EXISTS class_registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            class_id INTEGER,
            registration_date DATETIME,
            attended INTEGER DEFAULT 0,
            FOREIGN KEY(client_id) REFERENCES clients(id),
            FOREIGN KEY(class_id) REFERENCES group_classes(id)
        )''')

        # Client measurements and progress
        c.execute('''CREATE TABLE IF NOT EXISTS client_measurements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            measurement_date DATE,
            weight REAL,
            height REAL,
            chest REAL,
            waist REAL,
            hips REAL,
            bmi REAL,
            notes TEXT,
            FOREIGN KEY(client_id) REFERENCES clients(id)
        )''')

        # Training history
        c.execute('''CREATE TABLE IF NOT EXISTS training_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            activity_type TEXT,
            activity_date DATETIME,
            duration INTEGER,
            calories_burned INTEGER,
            notes TEXT,
            FOREIGN KEY(client_id) REFERENCES clients(id)
        )''')

        # Complaints and suggestions
        c.execute('''CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            type TEXT,
            subject TEXT,
            message TEXT,
            status TEXT DEFAULT 'new',
            created_date DATETIME,
            resolved_date DATETIME,
            FOREIGN KEY(client_id) REFERENCES clients(id)
        )''')

        self._create_default_data(c)
        conn.commit()
        conn.close()

    def _create_default_data(self, c):
        # Create default users
        users = [
            ('admin', 'admin', 'admin', 'Главный Админ', '+79990000001', 'admin@club.ru'),
            ('director', 'director', 'director', 'Директор Клуба', '+79990000002', 'director@club.ru'),
            ('trainer1', 'pass', 'trainer', 'Алексей Тренеров', '+79990000003', 'trainer1@club.ru'),
            ('trainer2', 'pass', 'trainer', 'Мария Тренерова', '+79990000004', 'trainer2@club.ru'),
            ('client1', 'pass', 'client', 'Иван Клиентов', '+79990000005', 'client1@mail.ru')
        ]

        for user in users:
            c.execute('''INSERT OR IGNORE INTO users 
                        (username, password, role, full_name, phone, email, created_date) 
                        VALUES (?, ?, ?, ?, ?, ?, ?)''',
                      (*user, date.today().isoformat()))

        # Create client profile
        c.execute("SELECT id FROM users WHERE username='client1'")
        res = c.fetchone()
        if res:
            uid = res[0]
            c.execute('''INSERT OR IGNORE INTO clients 
                        (user_id, membership_type, membership_start, membership_end, visits_total, visits_remaining, goals) 
                        VALUES (?, ?, ?, ?, ?, ?, ?)''',
                      (uid, 'Premium', date.today().isoformat(),
                       (date.today() + timedelta(days=365)).isoformat(), 50, 45, 'Похудение, укрепление мышц'))

        # Create sample group classes
        c.execute("SELECT id FROM users WHERE username='trainer1'")
        trainer1_id = c.fetchone()[0]
        c.execute("SELECT id FROM users WHERE username='trainer2'")
        trainer2_id = c.fetchone()[0]

        sample_classes = [
            ('Йога для начинающих', trainer1_id, 'Зал А',
             (datetime.now() + timedelta(days=1, hours=10)).strftime('%Y-%m-%d %H:%M:%S'), 60, 15),
            ('Силовая тренировка', trainer2_id, 'Зал Б',
             (datetime.now() + timedelta(days=2, hours=18)).strftime('%Y-%m-%d %H:%M:%S'), 90, 10),
            ('Кардио-занятие', trainer1_id, 'Зал В',
             (datetime.now() + timedelta(days=3, hours=9)).strftime('%Y-%m-%d %H:%M:%S'), 45, 20),
            ('Стретчинг', trainer2_id, 'Зал А',
             (datetime.now() + timedelta(days=1, hours=19)).strftime('%Y-%m-%d %H:%M:%S'), 60, 12),
            ('Пилатес', trainer1_id, 'Зал Б',
             (datetime.now() + timedelta(days=4, hours=11)).strftime('%Y-%m-%d %H:%M:%S'), 60, 8),
            ('Функциональный тренинг', trainer2_id, 'Зал В',
             (datetime.now() + timedelta(days=5, hours=17)).strftime('%Y-%m-%d %H:%M:%S'), 75, 12)
        ]

        for class_data in sample_classes:
            c.execute('''INSERT OR IGNORE INTO group_classes 
                        (name, trainer_id, hall, date_time, duration, max_participants) 
                        VALUES (?, ?, ?, ?, ?, ?)''', class_data)

    def login_user(self, username, password):
        with self.get_connection() as conn:
            cur = conn.execute('SELECT * FROM users WHERE username=? AND password=?', (username, password))
            return cur.fetchone()

    def register_user(self, username, password, full_name, phone, email, role='client', visits_total=10):
        try:
            with self.get_connection() as conn:
                cur = conn.execute('''INSERT INTO users (username, password, role, full_name, phone, email, created_date) 
                                    VALUES (?, ?, ?, ?, ?, ?, ?)''',
                                   (username, password, role, full_name, phone, email, date.today().isoformat()))
                uid = cur.lastrowid

                if role == 'client':
                    conn.execute('''INSERT INTO clients (user_id, membership_type, membership_start, membership_end, visits_total, visits_remaining) 
                                  VALUES (?, ?, ?, ?, ?, ?)''',
                                 (uid, 'Standard', date.today().isoformat(),
                                  (date.today() + timedelta(days=30)).isoformat(), visits_total, visits_total))

                conn.commit()
                return True, None
        except sqlite3.IntegrityError:
            return False, "Пользователь с таким логином уже существует"
        except Exception as e:
            return False, str(e)

    def get_client_info(self, user_id):
        with self.get_connection() as conn:
            return conn.execute('''SELECT c.*, u.full_name, u.phone, u.email 
                                FROM clients c 
                                JOIN users u ON c.user_id = u.id 
                                WHERE u.id = ?''', (user_id,)).fetchone()

    def get_group_classes(self, upcoming_only=True):
        with self.get_connection() as conn:
            if upcoming_only:
                return conn.execute('''SELECT gc.*, u.full_name as trainer_name 
                                    FROM group_classes gc 
                                    JOIN users u ON gc.trainer_id = u.id 
                                    WHERE gc.date_time > datetime('now') 
                                    ORDER BY gc.date_time''').fetchall()
            else:
                return conn.execute('''SELECT gc.*, u.full_name as trainer_name 
                                    FROM group_classes gc 
                                    JOIN users u ON gc.trainer_id = u.id 
                                    ORDER BY gc.date_time DESC''').fetchall()

    def register_for_class(self, user_id, class_id):
        with self.get_connection() as conn:
            # Get client info
            client = conn.execute("SELECT id, visits_remaining FROM clients WHERE user_id=?", (user_id,)).fetchone()
            if not client:
                return False, "Профиль клиента не найден"

            client_id, visits_remaining = client

            if visits_remaining <= 0:
                return False, "Недостаточно посещений"

            # Check if already registered
            existing = conn.execute("SELECT id FROM class_registrations WHERE client_id=? AND class_id=?",
                                    (client_id, class_id)).fetchone()
            if existing:
                return False, "Вы уже записаны на это занятие"

            # Check class capacity
            class_info = conn.execute("SELECT current_participants, max_participants FROM group_classes WHERE id=?",
                                      (class_id,)).fetchone()
            if not class_info:
                return False, "Занятие не найдено"

            current, max_p = class_info
            if current >= max_p:
                return False, "Нет свободных мест"

            # Register for class
            conn.execute("INSERT INTO class_registrations (client_id, class_id, registration_date) VALUES (?, ?, ?)",
                         (client_id, class_id, datetime.now()))
            conn.execute("UPDATE group_classes SET current_participants = current_participants + 1 WHERE id=?",
                         (class_id,))
            conn.execute("UPDATE clients SET visits_remaining = visits_remaining - 1 WHERE id=?",
                         (client_id,))

            conn.commit()
            return True, "Успешная запись"

    def cancel_class_registration(self, user_id, class_id):
        with self.get_connection() as conn:
            client = conn.execute("SELECT id FROM clients WHERE user_id=?", (user_id,)).fetchone()
            if not client:
                return False, "Профиль клиента не найден"

            client_id = client[0]

            # Find registration
            reg = conn.execute("SELECT id FROM class_registrations WHERE client_id=? AND class_id=?",
                               (client_id, class_id)).fetchone()
            if not reg:
                return False, "Запись не найдена"

            # Cancel registration
            conn.execute("DELETE FROM class_registrations WHERE client_id=? AND class_id=?",
                         (client_id, class_id))
            conn.execute("UPDATE group_classes SET current_participants = current_participants - 1 WHERE id=?",
                         (class_id,))
            conn.execute("UPDATE clients SET visits_remaining = visits_remaining + 1 WHERE id=?",
                         (client_id,))

            conn.commit()
            return True, "Запись отменена"

    def book_personal_session(self, client_user_id, trainer_id, date_time, duration=60):
        with self.get_connection() as conn:
            client = conn.execute("SELECT id, visits_remaining FROM clients WHERE user_id=?",
                                  (client_user_id,)).fetchone()
            if not client:
                return False, "Профиль клиента не найден"

            client_id, visits_remaining = client

            if visits_remaining <= 0:
                return False, "Недостаточно посещений"

            # Check trainer availability
            conflict = conn.execute('''SELECT id FROM personal_sessions 
                                    WHERE trainer_id=? AND date_time BETWEEN datetime(?) AND datetime(?, ?)''',
                                    (trainer_id, date_time, date_time, f'+{duration} minutes')).fetchone()
            if conflict:
                return False, "Тренер занят в это время"

            # Book session
            conn.execute('''INSERT INTO personal_sessions (client_id, trainer_id, date_time, duration) 
                          VALUES (?, ?, ?, ?)''',
                         (client_id, trainer_id, date_time, duration))
            conn.execute("UPDATE clients SET visits_remaining = visits_remaining - 1 WHERE id=?",
                         (client_id,))

            conn.commit()
            return True, "Персональная тренировка забронирована"

    def get_client_bookings(self, user_id):
        with self.get_connection() as conn:
            return conn.execute('''SELECT gc.id, gc.name, gc.date_time, u.full_name, gc.hall, cr.attended
                                FROM class_registrations cr
                                JOIN clients c ON cr.client_id = c.id
                                JOIN group_classes gc ON cr.class_id = gc.id
                                LEFT JOIN users u ON gc.trainer_id = u.id
                                WHERE c.user_id = ?
                                ORDER BY gc.date_time DESC''', (user_id,)).fetchall()

    def get_training_history(self, user_id):
        with self.get_connection() as conn:
            return conn.execute('''SELECT activity_type, activity_date, duration, calories_burned, notes
                                FROM training_history
                                JOIN clients c ON training_history.client_id = c.id
                                WHERE c.user_id = ?
                                ORDER BY activity_date DESC''', (user_id,)).fetchall()

    def get_client_measurements(self, user_id):
        with self.get_connection() as conn:
            return conn.execute('''SELECT measurement_date, weight, height, chest, waist, hips, bmi, notes
                                FROM client_measurements
                                JOIN clients c ON client_measurements.client_id = c.id
                                WHERE c.user_id = ?
                                ORDER BY measurement_date DESC''', (user_id,)).fetchall()

    def add_measurement(self, user_id, weight, height, chest, waist, hips, notes):
        with self.get_connection() as conn:
            client = conn.execute("SELECT id FROM clients WHERE user_id=?", (user_id,)).fetchone()
            if not client:
                return False, "Клиент не найден"

            client_id = client[0]
            bmi = weight / ((height / 100) ** 2) if height else None

            conn.execute('''INSERT INTO client_measurements 
                          (client_id, measurement_date, weight, height, chest, waist, hips, bmi, notes)
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                         (client_id, date.today().isoformat(), weight, height, chest, waist, hips, bmi, notes))
            conn.commit()
            return True, "Замеры сохранены"

    def get_trainers(self):
        with self.get_connection() as conn:
            return conn.execute("SELECT id, full_name, phone FROM users WHERE role='trainer'").fetchall()

    def get_all_clients(self):
        with self.get_connection() as conn:
            return conn.execute('''SELECT u.id, u.full_name, u.phone, u.email, 
                                c.membership_type, c.membership_end, c.visits_remaining, c.membership_status
                                FROM users u
                                JOIN clients c ON u.id = c.user_id
                                ORDER BY u.full_name''').fetchall()

    def update_membership(self, user_id, membership_type, end_date, visits_total):
        with self.get_connection() as conn:
            conn.execute('''UPDATE clients 
                          SET membership_type=?, membership_end=?, visits_total=?, visits_remaining=?, membership_status='active'
                          WHERE user_id=?''',
                         (membership_type, end_date, visits_total, visits_total, user_id))
            conn.commit()
            return True

    def add_visits(self, user_id, additional_visits):
        with self.get_connection() as conn:
            client = conn.execute("SELECT visits_remaining, visits_total FROM clients WHERE user_id=?",
                                  (user_id,)).fetchone()
            if not client:
                return False, "Клиент не найден"

            current_remaining, current_total = client
            new_remaining = current_remaining + additional_visits
            new_total = current_total + additional_visits

            conn.execute('''UPDATE clients 
                          SET visits_remaining=?, visits_total=?
                          WHERE user_id=?''',
                         (new_remaining, new_total, user_id))
            conn.commit()
            return True, f"Добавлено {additional_visits} посещений"

    def block_client(self, user_id):
        with self.get_connection() as conn:
            conn.execute("UPDATE clients SET membership_status='blocked' WHERE user_id=?", (user_id,))
            conn.commit()
            return True


class RegisterClientDialog(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Регистрация нового клиента")
        self.setFixedSize(500, 600)
        self.setStyleSheet(STYLESHEET)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(24)
        layout.setContentsMargins(32, 32, 32, 32)

        title = QLabel("Регистрация нового клиента")
        title.setObjectName("CardTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        form = QFormLayout()
        form.setSpacing(16)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.inp_user = QLineEdit()
        self.inp_user.setPlaceholderText("Придумайте уникальный логин")
        self.inp_pass = QLineEdit()
        self.inp_pass.setPlaceholderText("Создайте пароль")
        self.inp_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.inp_name = QLineEdit()
        self.inp_name.setPlaceholderText("Иванов Иван Иванович")
        self.inp_phone = QLineEdit()
        self.inp_phone.setPlaceholderText("+7 999 123-45-67")
        self.inp_email = QLineEdit()
        self.inp_email.setPlaceholderText("example@mail.ru")

        self.inp_visits = QSpinBox()
        self.inp_visits.setRange(1, 1000)
        self.inp_visits.setValue(30)
        self.inp_visits.setSuffix(" посещений")

        self.inp_membership_type = QComboBox()
        self.inp_membership_type.addItems(["Trial", "Standard", "Premium", "VIP"])

        self.inp_membership_end = QDateEdit(date.today() + timedelta(days=30))
        self.inp_membership_end.setCalendarPopup(True)

        form.addRow("Логин:", self.inp_user)
        form.addRow("Пароль:", self.inp_pass)
        form.addRow("ФИО:", self.inp_name)
        form.addRow("Телефон:", self.inp_phone)
        form.addRow("Email:", self.inp_email)
        form.addRow("Количество посещений:", self.inp_visits)
        form.addRow("Тип абонемента:", self.inp_membership_type)
        form.addRow("Абонемент до:", self.inp_membership_end)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept_reg)
        btns.rejected.connect(self.reject)

        layout.addWidget(title)
        layout.addSpacing(24)
        layout.addLayout(form)
        layout.addWidget(btns)
        self.setLayout(layout)

    def accept_reg(self):
        u = self.inp_user.text()
        p = self.inp_pass.text()
        n = self.inp_name.text()
        phone = self.inp_phone.text()
        email = self.inp_email.text()
        visits_total = self.inp_visits.value()

        if not u or not p:
            QMessageBox.warning(self, "Ошибка", "Заполните логин и пароль")
            return

        ok, msg = self.db.register_user(u, p, n, phone, email, 'client', visits_total)
        if ok:
            # Обновляем тип абонемента и дату окончания
            user_id = self._get_user_id(u)
            if user_id:
                membership_type = self.inp_membership_type.currentText()
                end_date = self.inp_membership_end.date().toString("yyyy-MM-dd")
                self.db.update_membership(user_id, membership_type, end_date, visits_total)

            QMessageBox.information(self, "Успех", "Клиент успешно зарегистрирован!")
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", msg)

    def _get_user_id(self, username):
        with self.db.get_connection() as conn:
            result = conn.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
            return result[0] if result else None


class AddVisitsDialog(QDialog):
    def __init__(self, db, client_name):
        super().__init__()
        self.db = db
        self.client_name = client_name
        self.setWindowTitle(f"Добавить посещения - {client_name}")
        self.setFixedSize(400, 300)
        self.setStyleSheet(STYLESHEET)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(24)
        layout.setContentsMargins(32, 32, 32, 32)

        title = QLabel(f"Добавить посещения для\n{self.client_name}")
        title.setObjectName("CardTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setWordWrap(True)

        form = QFormLayout()
        form.setSpacing(16)

        self.inp_visits = QSpinBox()
        self.inp_visits.setRange(1, 1000)
        self.inp_visits.setValue(10)
        self.inp_visits.setSuffix(" посещений")

        self.inp_reason = QTextEdit()
        self.inp_reason.setMaximumHeight(80)
        self.inp_reason.setPlaceholderText("Причина добавления посещений...")

        form.addRow("Количество посещений:", self.inp_visits)
        form.addRow("Причина:", self.inp_reason)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept_add)
        btns.rejected.connect(self.reject)

        layout.addWidget(title)
        layout.addSpacing(24)
        layout.addLayout(form)
        layout.addWidget(btns)
        self.setLayout(layout)

    def accept_add(self):
        visits = self.inp_visits.value()
        reason = self.inp_reason.toPlainText()

        if not reason.strip():
            QMessageBox.warning(self, "Ошибка", "Укажите причину добавления посещений")
            return

        self.additional_visits = visits
        self.reason = reason
        self.accept()


class LoginWidget(QWidget):
    def __init__(self, db, on_login_success):
        super().__init__()
        self.db = db
        self.on_login_success = on_login_success
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(40, 40, 40, 40)

        # Main card
        card = QFrame()
        card.setObjectName("Card")
        card.setFixedWidth(420)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(28)

        # App title
        title = QLabel("Fitness Pro")
        title.setObjectName("MainTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Войдите в свою учетную запись")
        subtitle.setObjectName("Subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Form inputs
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Введите ваш логин")
        self.user_input.setMinimumHeight(50)

        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Введите ваш пароль")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setMinimumHeight(50)

        # Buttons
        login_btn = QPushButton("Войти в систему")
        login_btn.setMinimumHeight(50)
        login_btn.clicked.connect(self.handle_login)

        reg_btn = QPushButton("Создать новый аккаунт")
        reg_btn.setObjectName("Secondary")
        reg_btn.setMinimumHeight(50)
        reg_btn.clicked.connect(self.open_register)

        # Add widgets to card
        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(36)
        card_layout.addWidget(self.user_input)
        card_layout.addWidget(self.pass_input)
        card_layout.addSpacing(20)
        card_layout.addWidget(login_btn)
        card_layout.addWidget(reg_btn)

        layout.addWidget(card)
        self.setLayout(layout)

    def handle_login(self):
        u = self.user_input.text()
        p = self.pass_input.text()
        user = self.db.login_user(u, p)
        if user:
            user_data = {'id': user[0], 'username': user[1], 'role': user[3], 'name': user[4]}
            self.on_login_success(user_data)
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")

    def open_register(self):
        dlg = RegisterDialog(self.db)
        if dlg.exec():
            QMessageBox.information(self, "Успех", "Регистрация успешна! Теперь войдите.")


class RegisterDialog(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Создание аккаунта")
        self.setFixedSize(480, 520)
        self.setStyleSheet(STYLESHEET)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(28)
        layout.setContentsMargins(36, 36, 36, 36)

        title = QLabel("Создать новый аккаунт")
        title.setObjectName("CardTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        form = QFormLayout()
        form.setSpacing(20)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.inp_user = QLineEdit()
        self.inp_user.setPlaceholderText("Придумайте уникальный логин")
        self.inp_pass = QLineEdit()
        self.inp_pass.setPlaceholderText("Создайте надежный пароль")
        self.inp_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.inp_name = QLineEdit()
        self.inp_name.setPlaceholderText("Иванов Иван Иванович")
        self.inp_phone = QLineEdit()
        self.inp_phone.setPlaceholderText("+7 999 123-45-67")
        self.inp_email = QLineEdit()
        self.inp_email.setPlaceholderText("example@mail.ru")

        form.addRow("Логин:", self.inp_user)
        form.addRow("Пароль:", self.inp_pass)
        form.addRow("ФИО:", self.inp_name)
        form.addRow("Телефон:", self.inp_phone)
        form.addRow("Email:", self.inp_email)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept_reg)
        btns.rejected.connect(self.reject)

        layout.addWidget(title)
        layout.addSpacing(28)
        layout.addLayout(form)
        layout.addWidget(btns)
        self.setLayout(layout)

    def accept_reg(self):
        u = self.inp_user.text()
        p = self.inp_pass.text()
        n = self.inp_name.text()
        phone = self.inp_phone.text()
        email = self.inp_email.text()

        if not u or not p:
            QMessageBox.warning(self, "Ошибка", "Заполните логин и пароль")
            return

        ok, msg = self.db.register_user(u, p, n, phone, email, 'client')
        if ok:
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", msg)


class ClientPanel(QWidget):
    def __init__(self, db, user_data):
        super().__init__()
        self.db = db
        self.user = user_data
        self.init_ui()
        self.load_client_data()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(28)
        layout.setContentsMargins(32, 32, 32, 32)

        # Header
        header_layout = QHBoxLayout()

        welcome_label = QLabel(f"Добро пожаловать, {self.user['name']}!")
        welcome_label.setObjectName("MainTitle")

        self.metrics_layout = QHBoxLayout()
        self.metrics_layout.setSpacing(20)

        # Create metric cards
        self.visits_card = MetricCard("Осталось посещений", "0", "", "#4299E1")
        self.membership_card = MetricCard("Абонемент до", "---", "Статус: Активен", "#48BB78")
        self.bookings_card = MetricCard("Активных записей", "0", "Тренировки", "#ED8936")

        self.metrics_layout.addWidget(self.visits_card)
        self.metrics_layout.addWidget(self.membership_card)
        self.metrics_layout.addWidget(self.bookings_card)
        self.metrics_layout.addStretch()

        header_layout.addWidget(welcome_label)
        header_layout.addStretch()
        header_layout.addLayout(self.metrics_layout)

        layout.addLayout(header_layout)

        tabs = QTabWidget()
        tabs.setDocumentMode(True)

        # Tab 1: Dashboard
        tab_dashboard = QWidget()
        l_dashboard = QVBoxLayout(tab_dashboard)
        l_dashboard.setSpacing(28)

        # Recent activities
        activities_box = QGroupBox("Ближайшие тренировки")
        activities_layout = QVBoxLayout(activities_box)

        section_title = QLabel("Ваши предстоящие занятия")
        section_title.setObjectName("SectionTitle")
        activities_layout.addWidget(section_title)

        self.table_upcoming = QTableWidget()
        self.table_upcoming.setColumnCount(5)
        self.table_upcoming.setHorizontalHeaderLabels(["ID", "Тренировка", "Время", "Тренер", "Статус"])
        self.table_upcoming.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_upcoming.setMinimumHeight(300)
        self.table_upcoming.setMaximumHeight(400)
        activities_layout.addWidget(self.table_upcoming)

        l_dashboard.addWidget(activities_box)

        # Tab 2: Schedule
        tab_schedule = QWidget()
        l_schedule = QVBoxLayout(tab_schedule)
        l_schedule.setSpacing(28)

        # Group classes section
        group_box = QGroupBox("Групповые занятия")
        group_layout = QVBoxLayout(group_box)
        group_layout.setSpacing(20)

        h_group = QHBoxLayout()
        section_title = QLabel("Расписание доступных занятий")
        section_title.setObjectName("SectionTitle")
        btn_refresh_classes = QPushButton("Обновить расписание")
        btn_refresh_classes.setObjectName("Secondary")
        btn_refresh_classes.clicked.connect(self.refresh_classes)
        h_group.addWidget(section_title)
        h_group.addStretch()
        h_group.addWidget(btn_refresh_classes)

        self.table_classes = QTableWidget()
        self.table_classes.setColumnCount(6)
        self.table_classes.setHorizontalHeaderLabels(["ID", "Название", "Тренер", "Зал", "Время", "Места"])
        self.table_classes.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_classes.setMinimumHeight(400)
        self.table_classes.setMaximumHeight(600)
        group_layout.addWidget(self.table_classes)

        btn_layout = QHBoxLayout()
        btn_book = QPushButton("Записаться на занятие")
        btn_book.clicked.connect(self.book_class)
        btn_cancel = QPushButton("Отменить запись")
        btn_cancel.setObjectName("Danger")
        btn_cancel.clicked.connect(self.cancel_booking)

        btn_layout.addWidget(btn_book)
        btn_layout.addWidget(btn_cancel)
        btn_layout.addStretch()

        group_layout.addLayout(h_group)
        group_layout.addWidget(self.table_classes)
        group_layout.addLayout(btn_layout)

        # Personal training section
        personal_box = QGroupBox("Персональные тренировки")
        personal_layout = QVBoxLayout(personal_box)
        personal_layout.setSpacing(20)

        section_title = QLabel("Забронируйте персональную тренировку")
        section_title.setObjectName("SectionTitle")
        personal_layout.addWidget(section_title)

        form_personal = QFormLayout()
        form_personal.setSpacing(16)
        self.inp_trainer = QComboBox()
        self.inp_session_date = QDateEdit(date.today())
        self.inp_session_time = QTimeEdit(QTime(18, 0))
        self.inp_duration = QSpinBox()
        self.inp_duration.setRange(30, 180)
        self.inp_duration.setValue(60)
        self.inp_duration.setSuffix(" минут")

        trainers = self.db.get_trainers()
        for trainer in trainers:
            self.inp_trainer.addItem(trainer[1], trainer[0])

        form_personal.addRow("Тренер:", self.inp_trainer)
        form_personal.addRow("Дата занятия:", self.inp_session_date)
        form_personal.addRow("Время начала:", self.inp_session_time)
        form_personal.addRow("Длительность:", self.inp_duration)

        btn_book_personal = QPushButton("Забронировать персональную тренировку")
        btn_book_personal.clicked.connect(self.book_personal_session)

        personal_layout.addLayout(form_personal)
        personal_layout.addWidget(btn_book_personal)

        l_schedule.addWidget(group_box)
        l_schedule.addWidget(personal_box)

        # Tab 3: Progress
        tab_progress = QWidget()
        l_progress = QVBoxLayout(tab_progress)
        l_progress.setSpacing(28)

        # Measurements form
        measures_box = QGroupBox("Замеры тела")
        measures_layout = QVBoxLayout(measures_box)
        measures_layout.setSpacing(20)

        section_title = QLabel("Введите текущие параметры")
        section_title.setObjectName("SectionTitle")
        measures_layout.addWidget(section_title)

        form_measures = QFormLayout()
        form_measures.setSpacing(16)
        self.inp_weight = QSpinBox()
        self.inp_weight.setRange(30, 200)
        self.inp_weight.setSuffix(" кг")
        self.inp_height = QSpinBox()
        self.inp_height.setRange(100, 220)
        self.inp_height.setSuffix(" см")
        self.inp_chest = QSpinBox()
        self.inp_chest.setRange(50, 150)
        self.inp_chest.setSuffix(" см")
        self.inp_waist = QSpinBox()
        self.inp_waist.setRange(50, 150)
        self.inp_waist.setSuffix(" см")
        self.inp_hips = QSpinBox()
        self.inp_hips.setRange(50, 150)
        self.inp_hips.setSuffix(" см")
        self.inp_notes = QTextEdit()
        self.inp_notes.setMaximumHeight(100)
        self.inp_notes.setPlaceholderText("Дополнительные заметки и комментарии...")

        form_measures.addRow("Вес:", self.inp_weight)
        form_measures.addRow("Рост:", self.inp_height)
        form_measures.addRow("Обхват груди:", self.inp_chest)
        form_measures.addRow("Обхват талии:", self.inp_waist)
        form_measures.addRow("Обхват бедер:", self.inp_hips)
        form_measures.addRow("Заметки:", self.inp_notes)

        btn_save_measures = QPushButton("Сохранить замеры")
        btn_save_measures.clicked.connect(self.save_measurements)

        measures_layout.addLayout(form_measures)
        measures_layout.addWidget(btn_save_measures)

        # Progress table
        section_title = QLabel("История ваших замеров")
        section_title.setObjectName("SectionTitle")
        self.table_measures = QTableWidget()
        self.table_measures.setColumnCount(8)
        self.table_measures.setHorizontalHeaderLabels(
            ["Дата", "Вес", "Рост", "Грудь", "Талия", "Бедра", "ИМТ", "Заметки"])
        self.table_measures.setMinimumHeight(300)
        self.table_measures.setMaximumHeight(500)

        l_progress.addWidget(measures_box)
        l_progress.addWidget(section_title)
        l_progress.addWidget(self.table_measures)

        tabs.addTab(tab_dashboard, "📊 Дашборд")
        tabs.addTab(tab_schedule, "🎯 Расписание")
        tabs.addTab(tab_progress, "📈 Прогресс")

        layout.addWidget(tabs)
        self.setLayout(layout)

        self.notification_timer = QTimer()
        self.notification_timer.timeout.connect(self.check_notifications)
        self.notification_timer.start(60000)

    def load_client_data(self):
        client_info = self.db.get_client_info(self.user['id'])
        if client_info:
            visits_remaining = client_info[6]
            membership_end = client_info[4]

            # Update metric cards using the stored references
            self.visits_card.value_label.setText(str(visits_remaining))
            if membership_end:
                self.membership_card.value_label.setText(
                    membership_end.split('-')[2] + '.' + membership_end.split('-')[1])

            bookings = self.db.get_client_bookings(self.user['id'])
            upcoming_count = sum(1 for b in bookings if not b[5])  # attended is at index 5
            self.bookings_card.value_label.setText(str(upcoming_count))

        self.refresh_classes()
        self.refresh_upcoming()
        self.refresh_measurements()

    def refresh_classes(self):
        classes = self.db.get_group_classes()
        self.table_classes.setRowCount(0)
        for r, row in enumerate(classes):
            self.table_classes.insertRow(r)
            for c, val in enumerate(row):
                if c == 8:  # Skip price
                    continue
                if c == 7:  # Participants - show current/max
                    val = f"{row[7]}/{row[6]}"
                if c == 4:  # DateTime - format it
                    val = datetime.strptime(val, '%Y-%m-%d %H:%M:%S').strftime('%d.%m.%Y %H:%M')
                self.table_classes.setItem(r, c, QTableWidgetItem(str(val)))

    def refresh_upcoming(self):
        bookings = self.db.get_client_bookings(self.user['id'])
        self.table_upcoming.setRowCount(0)
        for r, row in enumerate(bookings[:10]):  # Показываем больше записей
            self.table_upcoming.insertRow(r)
            for c, val in enumerate(row):
                if c == 2:  # DateTime
                    val = datetime.strptime(val, '%Y-%m-%d %H:%M:%S').strftime('%d.%m.%Y %H:%M')
                elif c == 5:  # Attended
                    val = "✅ Посещено" if val else "⏳ Запланировано"
                self.table_upcoming.setItem(r, c, QTableWidgetItem(str(val)))

    def refresh_measurements(self):
        measures = self.db.get_client_measurements(self.user['id'])
        self.table_measures.setRowCount(0)
        for r, row in enumerate(measures):
            self.table_measures.insertRow(r)
            for c, val in enumerate(row):
                if c == 6 and val:  # BMI
                    val = f"{val:.1f}"
                self.table_measures.setItem(r, c, QTableWidgetItem(str(val) if val else ""))

    def book_class(self):
        cur_row = self.table_classes.currentRow()
        if cur_row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите занятие из списка")
            return

        class_id = int(self.table_classes.item(cur_row, 0).text())
        ok, msg = self.db.register_for_class(self.user['id'], class_id)
        if ok:
            QMessageBox.information(self, "Успех", msg)
            self.load_client_data()
        else:
            QMessageBox.warning(self, "Ошибка", msg)

    def cancel_booking(self):
        cur_row = self.table_upcoming.currentRow()
        if cur_row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите запись для отмены")
            return

        class_id = int(self.table_upcoming.item(cur_row, 0).text())  # Get class_id directly
        ok, msg = self.db.cancel_class_registration(self.user['id'], class_id)
        if ok:
            QMessageBox.information(self, "Успех", msg)
            self.load_client_data()
        else:
            QMessageBox.warning(self, "Ошибка", msg)

    def book_personal_session(self):
        trainer_id = self.inp_trainer.currentData()
        if not trainer_id:
            QMessageBox.warning(self, "Ошибка", "Выберите тренера")
            return

        date_str = self.inp_session_date.date().toString("yyyy-MM-dd")
        time_str = self.inp_session_time.time().toString("HH:mm")
        date_time = f"{date_str} {time_str}:00"
        duration = self.inp_duration.value()

        ok, msg = self.db.book_personal_session(self.user['id'], trainer_id, date_time, duration)
        if ok:
            QMessageBox.information(self, "Успех", msg)
            self.load_client_data()
        else:
            QMessageBox.warning(self, "Ошибка", msg)

    def save_measurements(self):
        weight = self.inp_weight.value()
        height = self.inp_height.value()
        chest = self.inp_chest.value()
        waist = self.inp_waist.value()
        hips = self.inp_hips.value()
        notes = self.inp_notes.toPlainText()

        ok, msg = self.db.add_measurement(self.user['id'], weight, height, chest, waist, hips, notes)
        if ok:
            QMessageBox.information(self, "Успех", msg)
            self.refresh_measurements()
            self.inp_notes.clear()
        else:
            QMessageBox.warning(self, "Ошибка", msg)

    def check_notifications(self):
        bookings = self.db.get_client_bookings(self.user['id'])
        now = datetime.now()

        for booking in bookings:
            if not booking[5]:  # Not attended yet
                class_time = datetime.strptime(booking[2], '%Y-%m-%d %H:%M:%S')
                time_diff = (class_time - now).total_seconds() / 3600

                if 0 < time_diff <= 2:
                    QMessageBox.information(self, "Напоминание",
                                            f"Через {int(time_diff * 60)} минут у вас занятие: {booking[1]}")


class AdminPanel(QWidget):
    def __init__(self, db, user_data):
        super().__init__()
        self.db = db
        self.user = user_data
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(28)
        layout.setContentsMargins(32, 32, 32, 32)

        header = QLabel(f"Панель администратора")
        header.setObjectName("MainTitle")
        layout.addWidget(header)

        tabs = QTabWidget()
        tabs.setDocumentMode(True)

        # Tab 1: Client Management
        tab_clients = QWidget()
        l_clients = QVBoxLayout(tab_clients)
        l_clients.setSpacing(28)

        section_title = QLabel("Управление клиентами")
        section_title.setObjectName("SectionTitle")
        l_clients.addWidget(section_title)

        # Buttons for client management
        btn_layout = QHBoxLayout()
        btn_register = QPushButton("➕ Зарегистрировать нового клиента")
        btn_register.clicked.connect(self.register_client)
        btn_add_visits = QPushButton("🎯 Добавить посещения")
        btn_add_visits.setObjectName("Success")
        btn_add_visits.clicked.connect(self.add_visits)
        btn_refresh = QPushButton("🔄 Обновить список")
        btn_refresh.setObjectName("Secondary")
        btn_refresh.clicked.connect(self.load_clients)

        btn_layout.addWidget(btn_register)
        btn_layout.addWidget(btn_add_visits)
        btn_layout.addWidget(btn_refresh)
        btn_layout.addStretch()

        l_clients.addLayout(btn_layout)

        self.table_clients = QTableWidget()
        self.table_clients.setColumnCount(8)
        self.table_clients.setHorizontalHeaderLabels(
            ["ID", "ФИО", "Телефон", "Email", "Абонемент", "До", "Осталось", "Статус"])
        self.table_clients.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_clients.setMinimumHeight(500)
        self.table_clients.setMaximumHeight(700)

        # Membership management
        membership_box = QGroupBox("Управление абонементами")
        membership_layout = QFormLayout(membership_box)
        membership_layout.setSpacing(16)

        self.inp_membership_type = QComboBox()
        self.inp_membership_type.addItems(["Trial", "Standard", "Premium", "VIP"])
        self.inp_membership_end = QDateEdit(date.today() + timedelta(days=30))
        self.inp_membership_visits = QSpinBox()
        self.inp_membership_visits.setRange(1, 1000)
        self.inp_membership_visits.setValue(30)

        btn_update_membership = QPushButton("Обновить абонемент")
        btn_update_membership.clicked.connect(self.update_membership)
        btn_block_client = QPushButton("Блокировать клиента")
        btn_block_client.setObjectName("Danger")
        btn_block_client.clicked.connect(self.block_client)

        membership_layout.addRow("Тип абонемента:", self.inp_membership_type)
        membership_layout.addRow("Действует до:", self.inp_membership_end)
        membership_layout.addRow("Количество посещений:", self.inp_membership_visits)
        membership_layout.addRow(btn_update_membership)
        membership_layout.addRow(btn_block_client)

        l_clients.addWidget(self.table_clients)
        l_clients.addWidget(membership_box)

        tabs.addTab(tab_clients, "👥 Клиенты")

        layout.addWidget(tabs)
        self.setLayout(layout)

        self.load_clients()

    def register_client(self):
        dlg = RegisterClientDialog(self.db)
        if dlg.exec():
            self.load_clients()

    def add_visits(self):
        cur_row = self.table_clients.currentRow()
        if cur_row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите клиента из списка")
            return

        user_id = int(self.table_clients.item(cur_row, 0).text())
        client_name = self.table_clients.item(cur_row, 1).text()

        dlg = AddVisitsDialog(self.db, client_name)
        if dlg.exec():
            additional_visits = dlg.additional_visits
            reason = dlg.reason

            ok, msg = self.db.add_visits(user_id, additional_visits)
            if ok:
                QMessageBox.information(self, "Успех", f"{msg}\nПричина: {reason}")
                self.load_clients()
            else:
                QMessageBox.warning(self, "Ошибка", msg)

    def load_clients(self):
        clients = self.db.get_all_clients()
        self.table_clients.setRowCount(0)
        for r, row in enumerate(clients):
            self.table_clients.insertRow(r)
            for c, val in enumerate(row):
                self.table_clients.setItem(r, c, QTableWidgetItem(str(val)))

    def update_membership(self):
        cur_row = self.table_clients.currentRow()
        if cur_row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите клиента")
            return

        user_id = int(self.table_clients.item(cur_row, 0).text())
        membership_type = self.inp_membership_type.currentText()
        end_date = self.inp_membership_end.date().toString("yyyy-MM-dd")
        visits_total = self.inp_membership_visits.value()

        if self.db.update_membership(user_id, membership_type, end_date, visits_total):
            QMessageBox.information(self, "Успех", "Абонемент обновлен")
            self.load_clients()

    def block_client(self):
        cur_row = self.table_clients.currentRow()
        if cur_row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите клиента")
            return

        user_id = int(self.table_clients.item(cur_row, 0).text())
        if self.db.block_client(user_id):
            QMessageBox.information(self, "Успех", "Клиент заблокирован")
            self.load_clients()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fitness Pro - Система управления фитнес-клубом")
        self.resize(1200, 900)

        self.db = Database()

        # Create scroll area for main content
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self.stack = QStackedWidget()
        self.scroll_area.setWidget(self.stack)
        self.setCentralWidget(self.scroll_area)

        self.login_widget = LoginWidget(self.db, self.on_login_success)
        self.stack.addWidget(self.login_widget)

        self.current_user = None

    def on_login_success(self, user_data):
        self.current_user = user_data

        role = user_data['role']
        panel = None

        if role == 'client':
            panel = ClientPanel(self.db, user_data)
        elif role == 'admin':
            panel = AdminPanel(self.db, user_data)
        else:
            panel = QLabel("Неизвестная роль")

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)

        # Top bar
        top_bar = QFrame()
        top_bar.setStyleSheet("background: white; border-bottom: 2px solid #E2E8F0;")
        top_bar_layout = QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(32, 16, 32, 16)

        user_info = QLabel(f"{user_data['name']} • {self.get_role_display(user_data['role'])}")
        user_info.setStyleSheet("font-weight: 600; color: #4A5568; font-size: 14px;")
        top_bar_layout.addWidget(user_info)
        top_bar_layout.addStretch()

        btn_logout = QPushButton("Выйти из системы")
        btn_logout.setObjectName("Secondary")
        btn_logout.setFixedWidth(140)
        btn_logout.clicked.connect(self.logout)
        top_bar_layout.addWidget(btn_logout)

        layout.addWidget(top_bar)
        layout.addWidget(panel)

        # Add container to stack
        self.stack.addWidget(container)
        self.stack.setCurrentWidget(container)

    def get_role_display(self, role):
        role_display = {
            'client': 'Клиент',
            'trainer': 'Тренер',
            'admin': 'Администратор',
            'director': 'Директор'
        }
        return role_display.get(role, role)

    def logout(self):
        self.current_user = None
        self.stack.setCurrentIndex(0)


def main():
    app = QApplication(sys.argv)

    # Set modern font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    app.setStyleSheet(STYLESHEET)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()