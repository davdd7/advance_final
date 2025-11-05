from typing import Tuple

from flask import Blueprint, Response, jsonify
from sqlalchemy import select

from app.db_models.models import Follow, User, db
from app.services.api_jobs import check_api
from app.services.errors import allow_exception, full_error_catch

users_bp = Blueprint("users", __name__)


@users_bp.route("/api/users/me", methods=["GET"])
@full_error_catch
@check_api
def get_main_page(user: User) -> Tuple[Response, int]:
    """
    Выдача страницы пользователя
    :param user: авторизованный пользователь
    :return: ответ сервера
    ---
    tags:
      - User
    parameters:
      - name: api-key
        in: header
        type: string
        required: true
    responses:
      200:
        description: Выдача данных пользователя
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
            user:
              type: object
              properties:
                id:
                  type: integer
                  example: 1
                name:
                  type: string
                  example: "Ivan Ivanov"
                followers:
                  type: array
                  items:
                    type: object
                    properties:
                      id:
                        type: integer
                        example: 2
                      name:
                        type: string
                        example: "Petya Petrov"
                following:
                  type: array
                  items:
                    type: object
                    properties:
                      id:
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

    return jsonify({"result": True, "user": user.to_json()}), 200


@users_bp.route("/api/users/<int:user_id>", methods=["GET"])
@full_error_catch
@check_api
def get_some_user(user: User, user_id: int) -> Tuple[Response, int]:
    """
    Получение информации по определенному пользователю
    :param user: авторизованный пользователь
    :param user_id: айди искомого
    :return: ответ сервера
    ---
    tags:
      - User
    parameters:
      - name: api-key
        in: header
        type: string
        required: true
      - name: user_id
        in: path
        type: string
        required: true
    responses:
      200:
        description: Выдача данных пользователя
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
            user:
              type: object
              properties:
                id:
                  type: integer
                  example: 1
                name:
                  type: string
                  example: "Ivan Ivanov"
                followers:
                  type: array
                  items:
                    type: object
                    properties:
                      id:
                        type: integer
                        example: 2
                      name:
                        type: string
                        example: "Petya Petrov"
                following:
                  type: array
                  items:
                    type: object
                    properties:
                      id:
                        type: integer
                        example: 2
                      name:
                        type: string
                        example: "Petya Petrov"
      400:
        description: Нет доступа к пользователю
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

    stmt = select(User).filter_by(id=user_id)
    user_selected = db.session.execute(stmt).scalar_one_or_none()

    if not user_selected:
        return jsonify({allow_exception()}), 400

    return jsonify({"result": True, "user": user_selected.to_json()}), 200


@users_bp.route("/api/users/<int:user_id>/follow", methods=["POST"])
@full_error_catch
@check_api
def follow_user(user: User, user_id: int) -> Tuple[Response, int]:
    """
    Подписаться на пользователя
    :param user: авторизованный пользователь
    :param user_id: айди кого фолловить
    :return: ответ сервера
    ---
    tags:
      - User
    parameters:
      - name: api-key
        in: header
        type: string
        required: true
      - name: user_id
        in: path
        type: string
        required: true
    responses:
      201:
        description: Успешно подписались
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
      400:
        description: Нет доступа к подписке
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

    following_user = db.session.execute(
        db.select(User).filter_by(id=user_id)
    ).scalar_one_or_none()
    if not following_user:
        return jsonify({allow_exception("No user for follow")}), 400

    new_follow = Follow(follower_id=user.id, following_id=following_user.id)

    db.session.add(new_follow)
    db.session.commit()

    return jsonify({"result": True}), 201


@users_bp.route("/api/users/<int:user_id>/follow", methods=["DELETE"])
@full_error_catch
@check_api
def delete_following(user: User, user_id: int) -> Tuple[Response, int]:
    """
    Отписаться от пользователя
    :param user: авторизованный пользователь
    :param user_id: айди от кого отписываться
    :return: ответ сервера
    ---
    tags:
      - User
    parameters:
      - name: api-key
        in: header
        type: string
        required: true
      - name: user_id
        in: path
        type: string
        required: true
    responses:
      204:
        description: Успешно отписались
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
      400:
        description: Нет доступа к пользователю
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

    following_user = db.session.execute(
        db.select(User).filter_by(id=user_id)
    ).scalar_one_or_none()

    if not following_user:
        return jsonify({allow_exception("No user for unfollowing")}), 400

    follow = db.session.execute(
        db.select(Follow).filter_by(follower_id=user.id, following_id=following_user.id)
    ).scalar_one_or_none()

    if not follow:
        return jsonify({allow_exception("No follow among users")}), 400

    db.session.delete(follow)
    db.session.commit()

    return jsonify({"result": True}), 204
