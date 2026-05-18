"""
auth.py — Blueprint для авторизації (логін / реєстрація / вихід)
URL-префікс: /auth/
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from . import db
from .models import User, Client
from .forms import LoginForm, RegisterForm
from datetime import date

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login/', methods=['GET', 'POST'])
def login():
    # Якщо вже залогінений — відразу на головну
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            # Після логіну відправляємо куди хотів потрапити, або на головну
            next_page = request.args.get('next')
            flash(f'Ласкаво просимо, {user.username}!', 'success')
            return redirect(next_page or url_for('main.index'))
        else:
            flash('Невірний логін або пароль', 'error')

    return render_template('auth/login.html', form=form)


@auth_bp.route('/logout/')
@login_required
def logout():
    flash('Ви вийшли з системи.', 'info')
    logout_user()
    return redirect(url_for('auth.login'))


@auth_bp.route('/register/', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = RegisterForm()
    if form.validate_on_submit():
        # Перевіряємо чи логін/email вже зайняті
        if User.query.filter_by(username=form.username.data).first():
            flash('Цей логін вже зайнятий', 'error')
            return render_template('auth/register.html', form=form)
        if User.query.filter_by(email=form.email.data).first():
            flash('Цей email вже зареєстрований', 'error')
            return render_template('auth/register.html', form=form)

        # Створюємо Client і User разом
        client = Client(
            name=form.username.data,
            birth_date=date(2000, 1, 1),   # заглушка, можна змінити в профілі
            phone='0000000000',
            email=form.email.data,
            role='client'
        )
        db.session.add(client)
        db.session.flush()  # щоб отримати client.id до commit

        user = User(username=form.username.data, email=form.email.data, client_id=client.id)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash('Реєстрація успішна! Тепер увійдіть.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', form=form)
