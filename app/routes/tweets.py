from flask import Blueprint, jsonify, request
from sqlalchemy import update

from app.services.api_jobs import check_api
from app.db_models.models import db, Tweet, Like, Media


tweets_bp = Blueprint('tweets', __name__)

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

    print("Список json твитов:\n{}".format([tweet.to_json() for tweet in user.all_tweets]))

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
    medias_id = response_data.get('tweet_media_ids')

    new_tweet = Tweet(content=content, user_id=user.id)

    db.session.add(new_tweet)
    db.session.commit()

    if medias_id:
      stmt = (
        update(Media)
        .where(Media.id.in_(medias_id), Media.tweet_id == None)
        .values(tweet_id=new_tweet.id)
      )
      db.session.execute(stmt)
      db.session.commit()


    return jsonify({
        "result": True,
        "tweet_id": new_tweet.id
    })


@tweets_bp.route("/api/tweets/<tweet_id>", methods=["DELETE"])
def delete_tweet(tweet_id):
    user = check_api()
    if not user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

    stmt = db.select(Tweet).filter_by(id=tweet_id, user_id=user.id)
    
    tweet = db.session.execute(stmt).scalar_one_or_none()

    # Какая-то фигня у меня с визуальной частью Выдает ок удален...

    if not tweet:
        
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к твиту не доступен",
                "error_message": "Не совпадает айди пользователя и твита"
            }
        )

    db.session.delete(tweet)
    db.session.commit()

    return jsonify(
        {
            "result": True
        }
    )


@tweets_bp.route("/api/tweets/<tweet_id>/likes", methods=["POST"])
def set_like(tweet_id):

    user = check_api()
    if not user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

    # Функция дублируется. Добавить поперти в класс

    stmt = db.select(Tweet).filter_by(id=tweet_id)
    
    tweet = db.session.execute(stmt).scalar_one_or_none()

    if not tweet:
        
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к твиту не доступен",
                "error_message": "Не совпадает айди пользователя и твита"
            }
        )
      
    new_like = Like(user_id=user.id, tweet_id=tweet.id)

    db.session.add(new_like)
    db.session.commit()

    return jsonify(
        {
            "result": True
        }
    )


@tweets_bp.route("/api/tweets/<tweet_id>/likes", methods=["DELETE"])
def delete_like(tweet_id):

    user = check_api()
    if not user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

    # Функция дублируется. Добавить поперти в класс

    stmt = db.select(Tweet).filter_by(id=tweet_id)
    
    tweet = db.session.execute(stmt).scalar_one_or_none()

    if not tweet:
        
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к твиту не доступен",
                "error_message": "Не совпадает айди пользователя и твита"
            }
        )

    like = db.session.execute(
      db.select(Like).filter_by(user_id=user.id, tweet_id=tweet.id)
    ).scalar_one_or_none()

    if not like:
        
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к лайку не доступен",
                "error_message": "Не совпадает айди пользователя и твита"
            }
        )

    db.session.delete(like)
    db.session.commit()

    return jsonify(
        {
            "result": True
        }
    )
