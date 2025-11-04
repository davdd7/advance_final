def test_api_header(client):
    response = client.post("api/tweets", json={}, headers={"api-key": "no"})

    assert response.get_json()["error_message"] == "Невалидный api-key"

    response = client.post("api/tweets", json={}, headers={})

    assert response.get_json()["error_message"] == "Не передан ключ-идентификатор"
