import pytest
from flask import Flask
from flask.testing import FlaskClient
from flask_sqlalchemy.session import Session

from app import create_app
from app.db_models.models import db


@pytest.fixture(scope="session")
def my_app() -> Flask:
    """
    Создание приложения для теста
    :return: приложение Flask
    """
    import tempfile

    tmp_dir = tempfile.mkdtemp()

    _app = create_app(
        {
            "TESTING": True,
            "INSTANCE_PATH": tmp_dir,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "SQLALCHEMY_TRACK_MODIFICATIONS": False,
            "WTF_CSRF_ENABLED": False,
        }
    )

    yield _app

    with _app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(my_app: Flask) -> FlaskClient:
    """
    Создание клиента для тестов
    :param my_app: Приложение-фикстура
    :return: клиент
    """
    yield my_app.test_client()


@pytest.fixture
def db_session(my_app: Flask) -> Session:
    """
    Создание сессии
    :param my_app: приложение-фикстура
    :return: сессия для работы с БД
    """
    with my_app.app_context():
        yield db.session
        db.session.rollback()
