from flask.testing import FlaskClient
from flask_sqlalchemy.session import Session

from app.db_models.models import Follow, User


def test_create_follow(db_session: Session, client: FlaskClient) -> None:
    """
    Проверка создание связи Фоллоу
    :param db_session: сессия БД
    :param client: клиент
    :return: None
    """
    user1 = User(name="Bob", api="bobapi")
    user2 = User(name="Pop", api="popapi")

    db_session.add_all([user1, user2])
    db_session.flush()

    response = client.post(
        "/api/users/{}/follow".format("no"), headers={"api-key": "bobapi"}
    )

    assert response.status_code == 500
    assert response.get_json()["error_message"] == "unhashable type: 'dict'"

    response = client.post(
        "/api/users/{}/follow".format(user2.id), headers={"api-key": "bobapi"}
    )

    assert response.status_code == 201


def test_delete_follow(client: FlaskClient, db_session: Session) -> None:
    """
    Проверка удаления подписки
    :param client: клиент
    :param db_session: сессия БД
    :return: None
    """
    user1 = User(name="Bob", api="bobapi2")
    user2 = User(name="Pop", api="popapi2")

    db_session.add_all([user1, user2])
    db_session.flush()

    follow = Follow(follower_id=user1.id, following_id=user2.id)

    db_session.add(follow)
    db_session.flush()

    response = client.delete(
        "/api/users/{}/follow".format(user2.id), headers={"api-key": "bobapi2"}
    )

    assert response.status_code == 204
