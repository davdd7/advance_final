from functools import wraps
from typing import Any, Callable, Dict, Tuple

from flask import Response, jsonify


def full_error_catch(f) -> Callable:
    """
    Отлавливатель ошибок общий
    :param f: декорируемая функция
    :return: возвращает функцию
    """

    @wraps(f)
    def decorator(*args, **kwargs) -> Callable | Tuple[Response, int] | Any:
        try:
            return f(*args, **kwargs)
        except Exception as e:
            return (
                jsonify(
                    {
                        "result": False,
                        "error_type": type(e).__name__,
                        "error_message": str(e),
                    }
                ),
                500,
            )

    return decorator


def file_exception(err_msg) -> Dict:
    """
    Ошибка работы с файлом
    :param err_msg: сообщение об ошибке
    :return: Dict
    """
    return {"result": False, "error_type": "FileException", "error_message": err_msg}


def allow_exception(err_msg="Not allowed") -> Dict:
    """
    Ошибка доступа (возможны при багах в транзакциях)
    :param err_msg: Сообщение для вывода
    :return: Dict
    """
    return {"result": False, "error_type": "AllowError", "error_message": err_msg}
