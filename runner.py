from app import create_app, db
from app.models import User, Client, Contract, InsuranceProduct
from datetime import date
import os

app = create_app()


def init_db():
    """Заповнює БД тестовими даними при першому запуску"""
    with app.app_context():
        # Створюємо папку instance якщо немає
        os.makedirs('instance', exist_ok=True)
        db.create_all()

        if Client.query.count() == 0:
            # Тестові клієнти
            admin_client = Client(
                id=1, name='Адмін', birth_date=date(1990, 1, 1),
                phone='1234567890', email='admin@test.com', role='admin'
            )
            client2 = Client(
                id=2, name='Володя', birth_date=date(1995, 5, 5),
                phone='1234567891', email='vol@test.com', role='client'
            )
            client3 = Client(
                id=3, name='Олесь', birth_date=date(2000, 10, 10),
                phone='1234567892', email='oles@test.com', role='client'
            )
            db.session.add_all([admin_client, client2, client3])
            db.session.commit()
            print('✅ Тестові клієнти додані')

        if User.query.count() == 0:
            # Тестові юзери (прив'язані до клієнтів)
            admin_user = User(username='admin', email='admin@test.com', client_id=1)
            admin_user.set_password('admin123')

            user2 = User(username='volodya', email='vol@test.com', client_id=2)
            user2.set_password('pass123')

            user3 = User(username='oles', email='oles@test.com', client_id=3)
            user3.set_password('pass123')

            db.session.add_all([admin_user, user2, user3])
            db.session.commit()
            print('✅ Тестові користувачі додані')
            print('   Адмін:   login=admin    password=admin123')
            print('   Клієнт:  login=volodya  password=pass123')
            print('   Клієнт:  login=oles     password=pass123')

        if InsuranceProduct.query.count() == 0:
            products = [
                InsuranceProduct(name='Розширене покриття', description='Додаткове покриття операцій',
                                 base_price=200, risk_level='medium'),
                InsuranceProduct(name='Страхування від COVID-19', description='Захист від коронавірусу',
                                 base_price=150, risk_level='high'),
                InsuranceProduct(name='Допомога при травмах', description='Виплати при переломах',
                                 base_price=100, risk_level='low'),
            ]
            db.session.add_all(products)
            db.session.commit()
            print('✅ Тестові продукти додані')


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
