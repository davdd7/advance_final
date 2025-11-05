from typing import Tuple

from flask import Blueprint, Response, current_app, send_from_directory

from app.services.errors import full_error_catch

hp_bp = Blueprint("home_page", __name__)


@hp_bp.route("/", methods=["GET"])
@full_error_catch
def get_homepage() -> Tuple[Response, int]:
    """
    Получение базовой страницы
    ---
    tags:
      - Main page
    response:
      200:
        description: Отдача базовой страницы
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
    resp = send_from_directory(current_app.static_folder, "index.html")  # noqa

    return resp, 200
