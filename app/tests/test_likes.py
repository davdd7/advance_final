from flask.testing import FlaskClient
from flask_sqlalchemy.session import Session
from sqlalchemy import select

from app.db_models.models import Like, User


def test_set_like(client: FlaskClient, db_session: Session) -> None:
    """
    Проверка постановки лайка
    :param client: клиент
    :param db_session: сессия
    :return: None
    """
    data = {"tweet_data": "Hello from tweet"}
    response = client.post("/api/tweets", json=data, headers={"api-key": "test"})
    tweet_id = response.get_json()["tweet_id"]

    response = client.post(
        "/api/tweets/{}/likes".format(tweet_id), headers={"api-key": "test"}
    )

    assert response.status_code == 201

    user = db_session.execute(select(User).filter_by(api="test")).scalar_one_or_none()
    stmt = select(Like).filter_by(user_id=user.id)
    like = db_session.execute(stmt).scalar_one_or_none()

    assert like


def test_delete_like(client: FlaskClient) -> None:
    """
    Проверка удаления лайка
    :param client: клиент
    :return: None
    """
    data = {"tweet_data": "Hello from tweet"}
    response = client.post("/api/tweets", json=data, headers={"api-key": "test"})
    tweet_id = response.get_json()["tweet_id"]

    response = client.post(
        "/api/tweets/{}/likes".format(tweet_id), headers={"api-key": "test"}
    )

    assert response.status_code == 201

    response = client.delete(
        "/api/tweets/{}/likes".format(tweet_id), headers={"api-key": "user2"}
    )

    assert response.get_json()["error_type"] == "AllowError"

    response = client.delete(
        "/api/tweets/{}/likes".format(tweet_id), headers={"api-key": "test"}
    )

    assert response.status_code == 204
