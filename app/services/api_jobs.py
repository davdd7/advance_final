from functools import wraps
from typing import Callable, Tuple

from flask import Response, jsonify, request
from sqlalchemy import select

from app.db_models.models import User, db


def check_api(f) -> Callable:
    """
    Проверка API
    :param f: функция
    :return: возвращает результат или ошибку
    """

    @wraps(f)
    def decorated_function(*args, **kwargs) -> Tuple[Response, int] | Callable:
        api_header = request.headers.get("api-key")
        if not api_header:
            return (
                jsonify(
                    {
                        "result": False,
                        "error_type": "API-Key-Error",
                        "error_message": "Не передан ключ-идентификатор",
                    }
                ),
                400,
            )

        stmt = select(User).filter_by(api=api_header)

        user = db.session.execute(stmt).scalar_one_or_none()

        if not user:
            return (
                jsonify(
                    {
                        "result": False,
                        "error_type": "API-Key-Error",
                        "error_message": "Невалидный api-key",
                    }
                ),
                400,
            )

        return f(user, *args, **kwargs)

    return decorated_function
