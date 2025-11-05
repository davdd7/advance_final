from flask.testing import FlaskClient


def test_get_tweets(client: FlaskClient) -> None:
    """
    Проверка получения списка твитов
    :param client: клиент
    :return: None
    """
    response = client.get("/api/tweets", headers={"api-key": "test"})

    assert response.status_code == 200

    assert "tweets" in response.get_json()


def test_create_tweet(client: FlaskClient) -> None:
    """
    Проверка создания твита
    :param client: клиент
    :return: None
    """
    data = {
        "tweet_data": "Hello from tweet!",
    }

    response = client.post("/api/tweets", json=data, headers={"api-key": "test"})

    assert response.status_code == 201

    response = client.post("/api/tweets", json={}, headers={"api-key": "test"})

    assert response.get_json()["error_message"] == "No content"


def test_delete_tweet(client: FlaskClient) -> None:
    """
    Проверка удаления твита
    :param client: клиент
    :return: None
    """
    data = {"tweet_data": "New tweet"}
    response = client.post("/api/tweets", json=data, headers={"api-key": "test"})

    tweet_id = response.get_json()["tweet_id"]

    response = client.delete(
        "/api/tweets/{}".format(tweet_id), headers={"api-key": "test"}
    )

    assert response.status_code == 204

    response = client.post("/api/tweets", json=data, headers={"api-key": "test"})

    tweet_id = response.get_json()["tweet_id"]

    response = client.delete(
        "/api/tweets/{}".format(tweet_id), headers={"api-key": "user2"}
    )

    assert response.status_code == 400
