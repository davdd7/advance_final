from flask.testing import FlaskClient


def test_api_header(client: FlaskClient) -> None:
    """
    Проверка валидного апи в хедере
    :param client: тестовый клиент
    :return: None
    """
    response = client.post("api/tweets", json={}, headers={"api-key": "no"})

    assert response.get_json()["error_message"] == "Невалидный api-key"

    response = client.post("api/tweets", json={}, headers={})

    assert response.get_json()["error_message"] == "Не передан ключ-идентификатор"
