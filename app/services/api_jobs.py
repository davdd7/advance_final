from functools import wraps

from flask import request, jsonify
from sqlalchemy import select

from app.db_models.models import User, db


def check_api(f):
    """
    Проверка API
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_header = request.headers.get("api-key")
        if not api_header:
            return jsonify(
                {
                    "result": False,
                    "error_type": "API-Key-Error",
                    "error_message": "Не передан ключ-идентификатор",
                }
            )

        stmt = select(User).filter_by(api=api_header)

        user = db.session.execute(stmt).scalar_one_or_none()

        if not user:
            return jsonify(
                {
                    "result": False,
                    "error_type": "API-Key-Error",
                    "error_message": "Невалидный api-key",
                }
            )

        return f(user, *args, **kwargs)
    
    return decorated_function
