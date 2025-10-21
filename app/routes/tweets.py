from flask import Blueprint, jsonify, request

from app.services.api_jobs import check_api
from app.db_models.models import db, Tweet


tweets_bp = Blueprint('tweets', __name__)

test_list = [
                 {"id": i + 1,
                  "content": f"hello from {i}",
                  "attachments": [],
                  "author": {"id": 1,"name": "Ваня1" },
                  "likes": [{"user_id": 2, "name": "Петя2" }]}
                 for i in range(10)
             ]


@tweets_bp.route('/api/tweets', methods=['GET'])
def get_tweets():

    user = check_api()

    if not user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

    # Нужно получить мои твиты
    # Нужно получить твиты подписанных

    # При возврате твитов, нужно учитывать подписки на пользователей.
    # Если подписан на него - получаешь твиты. Иначе - нет


    return jsonify(
        {"result": True,
         "tweets": [tweet.to_json() for tweet in user.all_tweets]
         })


@tweets_bp.route('/api/tweets', methods=['POST'])
def create_tweet():
    user = check_api()

    if not user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

    response_data = request.get_json()

    content = response_data.get('tweet_data')

    new_tweet = Tweet(content=content, user_id=user.id)

    db.session.add(new_tweet)
    db.session.commit()


    return jsonify({
        "result": True,
        "tweet_id": new_tweet.id
    })


@tweets_bp.route("/api/tweets/<tweet_id>", methods=["DELETE"])
def delete_tweet(tweet_id):
    print(f"айди в удалении: {tweet_id}")
    print(test_list)
    # Здесь необходимо провести проверку, что твит принадлежит конкретно тому пользователю, который удаляет
    test_list.pop(int(tweet_id) - 1)

    return jsonify(
        {
            "result": True
        }
    )


@tweets_bp.route("/api/tweets/<tweet_id>/likes", methods=["POST"])
def set_like(tweet_id):

    for tweet in test_list:
        if tweet.get("id") == int(tweet_id):
            tweet["likes"].append({"user_id": 1, "name": "Paul"})

    return jsonify(
        {
            "result": True
        }
    )


@tweets_bp.route("/api/tweets/<tweet_id>/likes", methods=["DELETE"])
def delete_like(tweet_id):
    for tweet in test_list:
        if tweet.get("id") == int(tweet_id):
            c = 0
            for like in tweet["likes"]:
                if like["user_id"] == 1:
                    tweet["likes"].pop(c)
                    c += 1

    return jsonify(
        {
            "result": True
        }
    )
