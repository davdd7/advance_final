from flask import Blueprint, jsonify, request
from sqlalchemy import select

from app.services.api_jobs import check_api
from app.db_models.models import User, db


users_bp = Blueprint('users', __name__)

@users_bp.route('/api/users/me', methods=['GET'])
def get_main_page():

    user_id = check_api()

    if not user_id:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

    stmt = select(User).filter_by(id=user_id)
    user = db.session.execute(stmt).scalar_one_or_none()

    return jsonify({
        "result": True,
        "user": {
            "id": user.id,
            "name": user.name,
            "followers": [
                {
                    "id": 2,
                    "name": "str"
                }
            ],
            "following": [
                {
                }
            ]
        }
    })