"""
views.py — Blueprint з основними маршрутами (з лаби 6, оновлено для лаби 7)
"""
from flask import Blueprint, render_template, request, redirect, url_for, make_response, session, flash, abort
from flask_login import login_required, current_user
from . import db
from .models import Client, Contract, InsuranceProduct, Passport
from .forms import ClientForm, PassportForm, ContractForm, InsuranceProductForm
import json

main_bp = Blueprint('main', __name__)


# ========== ДОПОМІЖНІ ФУНКЦІЇ ==========

def get_current_client():
    """Повертає Client пов'язаний з поточним залогіненим юзером"""
    if current_user.is_authenticated and current_user.client:
        return current_user.client
    return None


def require_admin():
    """Перевіряє чи юзер адмін, якщо ні — 403"""
    if not current_user.is_authenticated or not current_user.is_admin:
        abort(403)


def get_last_viewed_contracts():
    last_viewed = request.cookies.get('last_viewed_contracts')
    if last_viewed:
        try:
            ids = json.loads(last_viewed)
            return Contract.query.filter(Contract.id.in_(ids)).limit(5).all()
        except Exception:
            return []
    return []


# ========== ГОЛОВНІ СТОРІНКИ ==========

@main_bp.route('/')
def index():
    previous_page = session.get('last_page', 'жодної')
    session['last_page'] = request.path
    products = [
        {'name': 'Базове страхування', 'price': 500},
        {'name': 'Преміум страхування', 'price': 1000},
        {'name': 'Сімейний поліс', 'price': 1500},
    ]
    return render_template('index.html', products=products,
                           last_viewed=get_last_viewed_contracts(),
                           previous_page=previous_page)


@main_bp.route('/about/')
def about():
    session['last_page'] = request.path
    return render_template('about.html')


@main_bp.route('/contacts/')
def contacts():
    session['last_page'] = request.path
    return render_template('contacts.html')


@main_bp.route('/calculate/<int:age>/')
def calculate(age):
    session['last_page'] = request.path
    cost = 200 + age * 10
    return render_template('calculate.html', age=age, cost=cost)


# ========== CRUD ДЛЯ КЛІЄНТІВ (тільки адмін) ==========

@main_bp.route('/clients/')
@login_required
def client_list():
    require_admin()
    session['last_page'] = request.path
    clients = Client.query.all()
    return render_template('clients/list.html', clients=clients)


@main_bp.route('/clients/create/', methods=['GET', 'POST'])
@login_required
def client_create():
    require_admin()
    form = ClientForm()
    if form.validate_on_submit():
        client = Client(
            name=form.name.data,
            birth_date=form.birth_date.data,
            phone=form.phone.data,
            email=form.email.data,
            role=form.role.data,
        )
        db.session.add(client)
        db.session.commit()
        flash('Клієнта додано.', 'success')
        return redirect(url_for('main.client_list'))
    return render_template('clients/form.html', form=form, title='Додати клієнта')


@main_bp.route('/clients/edit/<int:id>/', methods=['GET', 'POST'])
@login_required
def client_edit(id):
    require_admin()
    client = Client.query.get_or_404(id)
    form = ClientForm(obj=client)
    if form.validate_on_submit():
        client.name = form.name.data
        client.birth_date = form.birth_date.data
        client.phone = form.phone.data
        client.email = form.email.data
        client.role = form.role.data
        db.session.commit()
        flash('Клієнта оновлено.', 'success')
        return redirect(url_for('main.client_list'))
    return render_template('clients/form.html', form=form, title='Редагувати клієнта')


@main_bp.route('/clients/delete/<int:id>/')
@login_required
def client_delete(id):
    require_admin()
    client = Client.query.get_or_404(id)
    db.session.delete(client)
    db.session.commit()
    flash('Клієнта видалено.', 'success')
    return redirect(url_for('main.client_list'))


# ========== CRUD ДЛЯ ПАСПОРТІВ (один-до-одного) ==========

@main_bp.route('/passport/<int:client_id>/', methods=['GET', 'POST'])
@login_required
def passport_edit(client_id):
    current_client = get_current_client()
    # Адмін бачить всі, клієнт — тільки свій
    if not current_user.is_admin and (not current_client or current_client.id != client_id):
        abort(403)

    client = Client.query.get_or_404(client_id)
    passport = Passport.query.filter_by(client_id=client_id).first()
    form = PassportForm(obj=passport)

    if form.validate_on_submit():
        if passport:
            passport.series = form.series.data
            passport.number = form.number.data
            passport.issued_by = form.issued_by.data
            passport.issued_date = form.issued_date.data
        else:
            passport = Passport(
                client_id=client_id,
                series=form.series.data,
                number=form.number.data,
                issued_by=form.issued_by.data,
                issued_date=form.issued_date.data,
            )
            db.session.add(passport)
        db.session.commit()
        flash('Паспорт збережено.', 'success')
        return redirect(url_for('main.client_list') if current_user.is_admin else url_for('main.index'))

    return render_template('passports/form.html', form=form, client=client)


# ========== CRUD ДЛЯ ДОГОВОРІВ ==========

@main_bp.route('/contracts/')
@main_bp.route('/contracts/<int:client_id>/')
@login_required
def contract_list(client_id=None):
    current_client = get_current_client()
    session['last_page'] = request.path

    if current_user.is_admin:
        # Адмін бачить всі договори
        contracts = Contract.query.all()
        display_client = current_client
    else:
        if not current_client:
            abort(403)
        contracts = Contract.query.filter_by(client_id=current_client.id).all()
        display_client = current_client

    response = make_response(render_template(
        'contracts/list.html',
        contracts=contracts,
        current_client=display_client,
    ))
    contract_ids = [c.id for c in contracts[:5]]
    response.set_cookie('last_viewed_contracts', json.dumps(contract_ids), max_age=3600)
    return response


@main_bp.route('/contracts/create/', methods=['GET', 'POST'])
@main_bp.route('/contracts/create/<int:client_id>/', methods=['GET', 'POST'])
@login_required
def contract_create(client_id=None):
    current_client = get_current_client()

    if not current_user.is_admin:
        if not current_client:
            abort(403)
        client_id = current_client.id

    form = ContractForm()

    if form.validate_on_submit():
        real_client_id = form.client_id.data if current_user.is_admin else client_id
        contract = Contract(
            client_id=real_client_id,
            contract_type=form.contract_type.data,
            sum_insured=float(form.sum_insured.data),
            monthly_premium=float(form.monthly_premium.data),
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            is_active=form.is_active.data == 'True',
        )
        db.session.add(contract)
        db.session.commit()

        if form.products.data and form.products.data != 0:
            product = InsuranceProduct.query.get(form.products.data)
            if product:
                contract.products.append(product)
                db.session.commit()

        flash('Договір створено.', 'success')
        return redirect(url_for('main.contract_list'))

    if not current_user.is_admin and current_client:
        form.client_id.data = current_client.id
        form.client_id.render_kw = {'disabled': True}

    return render_template('contracts/form.html', form=form, current_client=current_client)


@main_bp.route('/contracts/edit/<int:id>/', methods=['GET', 'POST'])
@login_required
def contract_edit(id):
    current_client = get_current_client()
    contract = Contract.query.get_or_404(id)

    if not current_user.is_admin and (not current_client or contract.client_id != current_client.id):
        abort(403)

    form = ContractForm(obj=contract)

    if request.method == 'GET' and contract.products:
        form.products.data = contract.products[0].id

    if form.validate_on_submit():
        if current_user.is_admin:
            contract.client_id = form.client_id.data
        contract.contract_type = form.contract_type.data
        contract.sum_insured = float(form.sum_insured.data)
        contract.monthly_premium = float(form.monthly_premium.data)
        contract.start_date = form.start_date.data
        contract.end_date = form.end_date.data
        contract.is_active = form.is_active.data == 'True'

        contract.products.clear()
        if form.products.data and form.products.data != 0:
            product = InsuranceProduct.query.get(form.products.data)
            if product:
                contract.products.append(product)

        db.session.commit()
        flash('Договір оновлено.', 'success')
        return redirect(url_for('main.contract_list'))

    if not current_user.is_admin:
        form.client_id.render_kw = {'disabled': True}

    return render_template('contracts/form.html', form=form, current_client=current_client)


@main_bp.route('/contracts/delete/<int:id>/')
@login_required
def contract_delete(id):
    current_client = get_current_client()
    contract = Contract.query.get_or_404(id)

    if not current_user.is_admin and (not current_client or contract.client_id != current_client.id):
        abort(403)

    db.session.delete(contract)
    db.session.commit()
    flash('Договір видалено.', 'success')
    return redirect(url_for('main.contract_list'))


# ========== CRUD ДЛЯ ПРОДУКТІВ (багато-до-багатьох, тільки адмін) ==========

@main_bp.route('/products/')
@login_required
def product_list():
    require_admin()
    products = InsuranceProduct.query.all()
    return render_template('products/list.html', products=products)


@main_bp.route('/products/create/', methods=['GET', 'POST'])
@login_required
def product_create():
    require_admin()
    form = InsuranceProductForm()
    if form.validate_on_submit():
        product = InsuranceProduct(
            name=form.name.data,
            description=form.description.data,
            base_price=float(form.base_price.data),
            risk_level=form.risk_level.data,
        )
        db.session.add(product)
        db.session.commit()
        flash('Продукт додано.', 'success')
        return redirect(url_for('main.product_list'))
    return render_template('products/form.html', form=form, title='Додати продукт')


@main_bp.route('/products/edit/<int:id>/', methods=['GET', 'POST'])
@login_required
def product_edit(id):
    require_admin()
    product = InsuranceProduct.query.get_or_404(id)
    form = InsuranceProductForm(obj=product)
    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.base_price = float(form.base_price.data)
        product.risk_level = form.risk_level.data
        db.session.commit()
        flash('Продукт оновлено.', 'success')
        return redirect(url_for('main.product_list'))
    return render_template('products/form.html', form=form, title='Редагувати продукт')


@main_bp.route('/products/delete/<int:id>/')
@login_required
def product_delete(id):
    require_admin()
    product = InsuranceProduct.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('Продукт видалено.', 'success')
    return redirect(url_for('main.product_list'))


# ========== РУЧНА МІГРАЦІЯ ==========

@main_bp.route('/migrate/manual/')
@login_required
def manual_migrate():
    require_admin()
    import sqlite3, os
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance', 'insurance.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute('ALTER TABLE clients ADD COLUMN updated_at DATETIME')
        conn.commit()
        result = '✅ Ручна міграція: колонка "updated_at" додана до таблиці clients'
    except sqlite3.OperationalError as e:
        result = 'ℹ️ Колонка "updated_at" вже існує' if 'duplicate column name' in str(e) else f'❌ Помилка: {e}'
    finally:
        conn.close()
    return result


# ========== ОБРОБНИКИ ПОМИЛОК ==========

@main_bp.app_errorhandler(403)
def forbidden(e):
    return render_template('access_denied.html', message='Доступ заборонено. Недостатньо прав.'), 403


@main_bp.app_errorhandler(404)
def not_found(e):
    return render_template('access_denied.html', message='Сторінку не знайдено.'), 404
