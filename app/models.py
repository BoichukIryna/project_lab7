from . import db, login_manager
from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


# ========== МОДЕЛЬ КОРИСТУВАЧА (НОВА — для лаби 7) ==========
class User(db.Model, UserMixin):
    """Користувач системи (для авторизації через логін/пароль)"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password_hash = db.Column(db.String(256), nullable=False)
    # Зв'язок з клієнтом (один-до-одного: один User = один Client)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), unique=True, nullable=True)
    created_on = db.Column(db.DateTime, default=datetime.utcnow)
    updated_on = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    client = db.relationship('Client', backref='user', uselist=False)

    def __repr__(self):
        return f'<User {self.id}:{self.username}>'

    def set_password(self, password):
        """Хешуємо пароль перед збереженням"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Перевіряємо чи збігається пароль з хешем"""
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        """Перевірка чи є юзер адміном через пов'язаний Client"""
        return self.client and self.client.role == 'admin'


# Flask-Login: як завантажувати юзера за ID з сесії
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# ========== ІСНУЮЧІ МОДЕЛІ (з лаби 6, без змін) ==========

# 1. ОДИН-ДО-БАГАТЬОХ (Client → Contract)
class Client(db.Model):
    __tablename__ = 'clients'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    role = db.Column(db.String(20), default='client')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    contracts = db.relationship('Contract', backref='client', lazy=True, cascade='all, delete-orphan')
    passport = db.relationship('Passport', backref='client', uselist=False, cascade='all, delete-orphan')


# 2. ОДИН-ДО-ОДНОГО (Client → Passport)
class Passport(db.Model):
    __tablename__ = 'passports'

    id = db.Column(db.Integer, primary_key=True)
    series = db.Column(db.String(2), nullable=False)
    number = db.Column(db.String(6), nullable=False)
    issued_by = db.Column(db.String(200), nullable=False)
    issued_date = db.Column(db.Date, nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), unique=True, nullable=False)


# 3. ОДИН-ДО-БАГАТЬОХ (Contract)
class Contract(db.Model):
    __tablename__ = 'contracts'

    CONTRACT_TYPES = [
        ('Страхування життя'),
        ("Страхування здоров'я"),
        ('Страхування від нещасних випадків')
    ]

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    contract_type = db.Column(db.String(50), nullable=False)
    sum_insured = db.Column(db.Float, nullable=False)
    monthly_premium = db.Column(db.Float, nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    products = db.relationship('InsuranceProduct', secondary='contract_products', backref='contracts')


# 4. БАГАТО-ДО-БАГАТЬОХ (Contract ↔ InsuranceProduct)
class InsuranceProduct(db.Model):
    __tablename__ = 'insurance_products'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    base_price = db.Column(db.Float, nullable=False)
    risk_level = db.Column(db.String(20), default='medium')


# 5. ПРОМІЖНА ТАБЛИЦЯ ДЛЯ БАГАТО-ДО-БАГАТЬОХ
contract_products = db.Table(
    'contract_products',
    db.Column('contract_id', db.Integer, db.ForeignKey('contracts.id'), primary_key=True),
    db.Column('product_id', db.Integer, db.ForeignKey('insurance_products.id'), primary_key=True),
    db.Column('added_at', db.DateTime, default=datetime.utcnow)
)
