"""
admin.py — Blueprint для панелі адміністратора
URL-префікс: /admin/
"""
from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from . import db
from .models import User, Client, Contract, InsuranceProduct, Passport
from .forms import ClientForm

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    """Декоратор: дозволяє доступ тільки адмінам"""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    """Головна сторінка адмін-панелі зі статистикою"""
    stats = {
        'users': User.query.count(),
        'clients': Client.query.count(),
        'contracts': Contract.query.count(),
        'products': InsuranceProduct.query.count(),
        'active_contracts': Contract.query.filter_by(is_active=True).count(),
    }
    recent_users = User.query.order_by(User.created_on.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats, recent_users=recent_users)


# ---- Управління користувачами ----

@admin_bp.route('/users/')
@login_required
@admin_required
def user_list():
    users = User.query.all()
    return render_template('admin/user_list.html', users=users)


@admin_bp.route('/users/delete/<int:user_id>/')
@login_required
@admin_required
def user_delete(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Не можна видалити самого себе!', 'error')
        return redirect(url_for('admin.user_list'))
    db.session.delete(user)
    db.session.commit()
    flash('Користувача видалено.', 'success')
    return redirect(url_for('admin.user_list'))


@admin_bp.route('/users/toggle-admin/<int:user_id>/')
@login_required
@admin_required
def user_toggle_admin(user_id):
    """Переключення ролі admin/client"""
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Не можна змінити свою роль!', 'error')
        return redirect(url_for('admin.user_list'))
    if user.client:
        user.client.role = 'client' if user.client.role == 'admin' else 'admin'
        db.session.commit()
        flash(f'Роль {user.username} змінено на {user.client.role}.', 'success')
    return redirect(url_for('admin.user_list'))
