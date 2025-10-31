from flask import Blueprint, jsonify, request
from sqlalchemy import select

from app.services.api_jobs import check_api
from app.db_models.models import User, db, Follow


users_bp = Blueprint('users', __name__)

@users_bp.route('/api/users/me', methods=['GET'])
@check_api
def get_main_page(user):
    """
    Выдача страницы пользователя
    :param user:
    :return:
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
    """

    return jsonify({
        "result": True,
        "user": user.to_json()
    })

@users_bp.route('/api/users/<user_id>', methods=['GET'])
@check_api
def get_some_user(user, user_id):
    """
    Получение информации по определенному пользователю
    :param user:
    :param user_id:
    :return:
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
    """

    stmt = select(User).filter_by(id=user_id)
    user_selected = db.session.execute(stmt).scalar_one_or_none()

    if not user_selected:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

    return jsonify({
        "result": True,
        "user": user_selected.to_json()
    })

@users_bp.route("/api/users/<user_id>/follow", methods=["POST"])
@check_api
def follow_user(user, user_id):
    """
    Подписаться на пользователя
    :param user:
    :param user_id:
    :return:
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
    """

    following_user = db.session.execute(
      db.select(User).filter_by(id=user_id)
    ).scalar_one_or_none()
    if not following_user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

    new_follow = Follow(follower_id=user.id, following_id=following_user.id)

    db.session.add(new_follow)
    db.session.commit()

    return jsonify(
      {
        "result": True
      }
    ), 201

@users_bp.route("/api/users/<user_id>/follow", methods=["DELETE"])
@check_api
def delete_following(user, user_id):
    """
    Отписаться от пользователя
    :param user:
    :param user_id:
    :return:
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
        description: Успешно подписались
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
    """

    following_user = db.session.execute(
      db.select(User).filter_by(id=user_id)
    ).scalar_one_or_none()

    if not following_user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

    follow = db.session.execute(
      db.select(Follow).filter_by(
        follower_id=user.id, following_id=following_user.id
      )
    ).scalar_one_or_none()

    if not follow:
        return jsonify(
            {
                "result": False,
                "error_type": "Связь не найдена",
                "error_message": "Пользователь не верифицирован"
            }
        )

    db.session.delete(follow)
    db.session.commit()

    return jsonify(
      {
        "result": True
      }
    ), 204
    