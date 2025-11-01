def test_create_tweet(client):
    data= {
      "tweet_data": "Hello from tweet!",
    }

    response = client.post("/api/tweets", json=data, headers={"api-key": "test"})

    assert response.status_code == 201

    response = client.post("/api/tweets", json={}, headers={"api-key": "test"})

    assert response.get_json()["error_message"] == "No content"


def test_delete_tweet(client):
    data = {
        "tweet_data": "New tweet"
    }
    response = client.post("/api/tweets", json=data, headers={"api-key": "test"})

    tweet_id = response.get_json()["tweet_id"]

    response = client.delete("/api/tweets/{}".format(tweet_id), headers={"api-key": "test"})

    assert response.status_code == 204

    # hi there



