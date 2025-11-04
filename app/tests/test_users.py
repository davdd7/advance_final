from app.db_models.models import User, Follow


def test_create_follow(db_session, client):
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


def test_delete_follow(client, db_session):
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
