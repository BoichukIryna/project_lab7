import os

app_dir = os.path.abspath(os.path.dirname(__file__))


class BaseConfig:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-key-lab7'
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get('DEVELOPMENT_DATABASE_URI') or
        'sqlite:///' + os.path.join(app_dir, 'instance', 'insurance.db')
    )


class TestingConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get('TESTING_DATABASE_URI') or
        'sqlite:///' + os.path.join(app_dir, 'instance', 'insurance_test.db')
    )


class ProductionConfig(BaseConfig):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get('PRODUCTION_DATABASE_URI') or
        'sqlite:///' + os.path.join(app_dir, 'instance', 'insurance.db')
    )
