from flask_wtf import FlaskForm
from wtforms import (StringField, IntegerField, DecimalField, DateField,
                     SelectField, SubmitField, TextAreaField, BooleanField, PasswordField)
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional, EqualTo, ValidationError


# ========== ФОРМИ АВТОРИЗАЦІЇ (НОВІ — для лаби 7) ==========

class LoginForm(FlaskForm):
    username = StringField('Логін', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    remember = BooleanField('Запам\'ятати мене')
    submit = SubmitField('Увійти')


class RegisterForm(FlaskForm):
    username = StringField('Логін', validators=[DataRequired(), Length(min=3, max=50)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired(), Length(min=4)])
    password2 = PasswordField('Повторіть пароль', validators=[DataRequired(), EqualTo('password', message='Паролі не збігаються')])
    submit = SubmitField('Зареєструватись')


# ========== ІСНУЮЧІ ФОРМИ (з лаби 6) ==========

class ClientForm(FlaskForm):
    name = StringField('ПІБ', validators=[DataRequired(), Length(min=2, max=100)])
    birth_date = DateField('Дата народження', validators=[DataRequired()], format='%Y-%m-%d')
    phone = StringField('Телефон', validators=[DataRequired(), Length(max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    role = SelectField('Роль', choices=[('client', 'Клієнт'), ('admin', 'Адмін')], default='client')
    submit = SubmitField('Зберегти')


class PassportForm(FlaskForm):
    series = StringField('Серія (2 літери)', validators=[DataRequired(), Length(min=2, max=2)])
    number = StringField('Номер (6 цифр)', validators=[DataRequired(), Length(min=6, max=6)])
    issued_by = StringField('Ким виданий', validators=[DataRequired()])
    issued_date = DateField('Дата видачі', validators=[DataRequired()], format='%Y-%m-%d')
    submit = SubmitField('Зберегти')


class ContractForm(FlaskForm):
    from .models import Contract  # імпорт тут щоб уникнути кругового імпорту

    client_id = SelectField('Клієнт', coerce=int, validators=[DataRequired()])
    contract_type = SelectField('Тип страхування',
                                choices=[
                                    ('Страхування життя', 'Страхування життя'),
                                    ("Страхування здоров'я", "Страхування здоров'я"),
                                    ('Страхування від нещасних випадків', 'Страхування від нещасних випадків'),
                                ],
                                validators=[DataRequired()])
    sum_insured = DecimalField('Сума страхування (грн)', validators=[DataRequired(), NumberRange(min=1000)], places=2)
    monthly_premium = DecimalField('Щомісячний платіж (грн)', validators=[DataRequired(), NumberRange(min=50)], places=2)
    start_date = DateField('Дата початку', validators=[DataRequired()], format='%Y-%m-%d')
    end_date = DateField('Дата закінчення', validators=[DataRequired()], format='%Y-%m-%d')
    is_active = SelectField('Статус', choices=[('True', 'Активний'), ('False', 'Неактивний')], default='True')
    products = SelectField('Додаткові продукти', coerce=int, choices=[], validators=[Optional()])
    submit = SubmitField('Зберегти')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Client, InsuranceProduct
        self.client_id.choices = [(c.id, c.name) for c in Client.query.order_by('name').all()]
        self.products.choices = (
            [(0, '-- Без додаткових --')] +
            [(p.id, f'{p.name} (+{p.base_price} грн)') for p in InsuranceProduct.query.all()]
        )


class InsuranceProductForm(FlaskForm):
    name = StringField('Назва продукту', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Опис', validators=[Optional()])
    base_price = DecimalField('Базова ціна (грн)', validators=[DataRequired(), NumberRange(min=0)], places=2)
    risk_level = SelectField('Рівень ризику',
                             choices=[('low', 'Низький'), ('medium', 'Середній'), ('high', 'Високий')],
                             default='medium')
    submit = SubmitField('Зберегти')
