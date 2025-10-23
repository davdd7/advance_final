from flask import Blueprint, jsonify, request
from sqlalchemy import select

from app.services.api_jobs import check_api
from app.db_models.models import User, db, Follow


users_bp = Blueprint('users', __name__)

@users_bp.route('/api/users/me', methods=['GET'])
def get_main_page():

    user = check_api()

    if not user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

    stmt = select(User).filter_by(id=user.id)
    user = db.session.execute(stmt).scalar_one_or_none()

    return jsonify({
        "result": True,
        "user": user.to_json()
    })

@users_bp.route('/api/users/<user_id>', methods=['GET'])
def get_some_user(user_id):

    user = check_api()

    if not user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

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
def follow_user(user_id):
    user = check_api()
    if not user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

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
    )

@users_bp.route("/api/users/<user_id>/follow", methods=["DELETE"])
def delete_following(user_id):
    user = check_api()
    if not user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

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
    )
    