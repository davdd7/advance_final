import pytest

from app import create_app
from app.db_models.models import db


@pytest.fixture(scope="session")
def my_app():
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
def client(my_app):
    yield my_app.test_client()


@pytest.fixture
def db_session(my_app):
    with my_app.app_context():
        yield db.session
        db.session.rollback()
