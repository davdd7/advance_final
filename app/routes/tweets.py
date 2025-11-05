from typing import Tuple

from flask import Blueprint, Response, jsonify, request
from sqlalchemy import update

from app.db_models.models import Like, Media, Tweet, User, db
from app.services.api_jobs import check_api
from app.services.errors import allow_exception, full_error_catch

tweets_bp = Blueprint("tweets", __name__)


@tweets_bp.route("/api/tweets", methods=["GET"])
@full_error_catch
@check_api
def get_tweets(user: User) -> Tuple[Response, int]:
    """
    Получение списка твитов
    :param user: авторизованный пользователь
    :return: ответ сервера
    ---
    tags:
      - Tweet
    parameters:
      - name: api-key
        in: header
        type: string
        required: true
    responses:
      200:
        description: Твиты отправлены
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
            tweet:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                    example: 1
                  content:
                    type: string
                    example: "Hello from tweet!"
                  attachements:
                    type: array
                    items:
                      type: string
                      example: "link1"
                  author:
                    type: object
                    properties:
                      id:
                        type: integer
                        example: 1
                      name:
                        type: string
                        example: "Vanya Ivanov"
                  likes:
                    type: array
                    items:
                      type: object
                      properties:
                        user_id:
                          type: integer
                          example: 2
                        name:
                          type: string
                          example: "Petya Petrov"
      500:
        description: неизвестная ошибка
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: false
            error_type:
              type: string
              example: "TypeError"
            error_message:
              type: string
              example: "division by zero"
    """
    return (
        jsonify(
            {
                "result": True,
                "tweets": (
                    [tweet.to_json() for tweet in user.all_tweets]
                    if len(user.all_tweets) > 0
                    else []
                ),
            }
        ),
        200,
    )


@tweets_bp.route("/api/tweets", methods=["POST"])
@full_error_catch
@check_api
def create_tweet(user: User) -> Tuple[Response, int]:
    """
    Отправка твита
    :param user: авторизованный пользователь
    :return: ответ сервера
    ---
    tags:
      - Tweet
    parameters:
      - name: api-key
        in: header
        type: string
        required: true
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - tweet_data
          properties:
            tweet_data:
              type: string
              example: "Hello from tweet!"
            tweet_media_ids:
              type: array
              items:
                type: integer
                example: 3
    responses:
      201:
        description: Твит создан
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
            tweet_id:
              type: integer
              example: 2
      400:
        description: Превышен лимит картинок в твите
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: false
            error_type:
              type: string
              example: "ImageLimitError"
            error_message:
              type: string
              example: "Max 10 images in tweet"
      500:
        description: неизвестная ошибка
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: false
            error_type:
              type: string
              example: "TypeError"
            error_message:
              type: string
              example: "division by zero"

    """

    response_data = request.get_json()

    content = response_data.get("tweet_data")
    medias_id = response_data.get("tweet_media_ids")

    if not content or content == "":
        return (
            jsonify(
                {
                    "result": False,
                    "error_type": "ContentError",
                    "error_message": "No content",
                }
            ),
            400,
        )

    new_tweet = Tweet(content=content, user_id=user.id)

    db.session.add(new_tweet)
    db.session.flush()

    if medias_id:
        if len(medias_id) > 10:
            db.session.rollback()
            return (
                jsonify(
                    {
                        "result": False,
                        "error_type": "ImageLimitError",
                        "error_message": "Max 10 images in tweet",
                    }
                ),
                400,
            )
        stmt = (
            update(Media)
            .where(Media.id.in_(medias_id), Media.tweet_id.is_(None))
            .values(tweet_id=new_tweet.id)
        )
        db.session.execute(stmt)
    db.session.commit()

    return jsonify({"result": True, "tweet_id": new_tweet.id}), 201


@tweets_bp.route("/api/tweets/<int:tweet_id>", methods=["DELETE"])
@full_error_catch
@check_api
def delete_tweet(user: User, tweet_id: int) -> Tuple[Response, int]:
    """
    Удаление твита
    :param user: авторизованный пользователь
    :param tweet_id: айди искомого
    :return: ответ сервера
    ---
    tags:
      - Tweet
    parameters:
      - name: api-key
        in: header
        type: string
        required: true
      - name: tweet_id
        in: path
        required: true
        type: string
    responses:
      204:
        description: Твит удалён
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
      400:
        description: Нет доступа для удаления твита
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: false
            error_type:
              type: string
              example: "AllowError"
            error_message:
              type: string
              example: "Not allowed"
      500:
        description: неизвестная ошибка
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: false
            error_type:
              type: string
              example: "TypeError"
            error_message:
              type: string
              example: "division by zero"

    """

    stmt = db.select(Tweet).filter_by(id=tweet_id, user_id=user.id)
    tweet = db.session.execute(stmt).scalar_one_or_none()

    if not tweet:
        return jsonify(allow_exception()), 400

    db.session.delete(tweet)
    db.session.commit()

    return jsonify({"result": True}), 204


@tweets_bp.route("/api/tweets/<int:tweet_id>/likes", methods=["POST"])
@full_error_catch
@check_api
def set_like(user: User, tweet_id: int) -> Tuple[Response, int]:
    """
    Поставить лайк на пост
    :param user: авторизованный пользователь
    :param tweet_id: айди искомого
    :return: ответ сервера
    ---
    tags:
      - Like
    parameters:
      - name: api-key
        in: header
        type: string
        required: true
      - name: tweet_id
        in: path
        required: true
        type: string
    responses:
      201:
        description: Лайк добавлен
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
      400:
        description: Нет доступа для лайка
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: false
            error_type:
              type: string
              example: "AllowError"
            error_message:
              type: string
              example: "Not allowed"
      500:
        description: неизвестная ошибка
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: false
            error_type:
              type: string
              example: "TypeError"
            error_message:
              type: string
              example: "division by zero"

    """
    stmt = db.select(Tweet).filter_by(id=tweet_id)
    tweet = db.session.execute(stmt).scalar_one_or_none()

    if not tweet:

        return jsonify(allow_exception("Not allowed tweet")), 400

    new_like = Like(user_id=user.id, tweet_id=tweet.id)

    db.session.add(new_like)
    db.session.commit()

    return jsonify({"result": True}), 201


@tweets_bp.route("/api/tweets/<int:tweet_id>/likes", methods=["DELETE"])
@full_error_catch
@check_api
def delete_like(user: User, tweet_id: int) -> Tuple[Response, int]:
    """
    Удалить лайк с поста
    :param user: авторизованный пользователь
    :param tweet_id: айди искомого
    :return: ответ сервера
    ---
    tags:
      - Like
    parameters:
      - name: api-key
        in: header
        type: string
        required: true
      - name: tweet_id
        in: path
        required: true
        type: string
    responses:
      204:
        description: Лайк убрали
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
      400:
        description: Нет доступа для лайка
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: false
            error_type:
              type: string
              example: "AllowError"
            error_message:
              type: string
              example: "Not allowed"
      500:
        description: неизвестная ошибка
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: false
            error_type:
              type: string
              example: "TypeError"
            error_message:
              type: string
              example: "division by zero"

    """

    stmt = db.select(Tweet).filter_by(id=tweet_id)
    tweet = db.session.execute(stmt).scalar_one_or_none()

    if not tweet:

        return jsonify(allow_exception("Not allowed tweet")), 400

    like = db.session.execute(
        db.select(Like).filter_by(user_id=user.id, tweet_id=tweet.id)
    ).scalar_one_or_none()

    if not like:

        return jsonify(allow_exception("Not allowed like")), 400

    db.session.delete(like)
    db.session.commit()

    return jsonify({"result": True}), 204
