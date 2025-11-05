from typing import Tuple

from flask import Blueprint, Response, jsonify, request

from app.db_models.models import Media, User, db
from app.services.api_jobs import check_api
from app.services.errors import full_error_catch
from app.services.media_func import upload_file_to_supabase, validate_file

medias_bp = Blueprint("medias", __name__)


@medias_bp.route("/api/medias", methods=["POST"])
@full_error_catch
@check_api
def loading_images(user: User) -> Tuple[Response, int]:
    """
    Загрузка медиа
    :param user: авторизованный пользователь
    :return: ответ сервера
    ---
    tags:
      - Media
    parameters:
      - name: api-key
        in: header
        type: string
        required: true
      - name: file
        in: formData
        type: file
        required: false
        description: Картинка для поста
    responses:
      201:
        description: Картинка отправлена на УД
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: true
            media_id:
              type: integer
              example: 1
      400:
        description: Ошибка при проверке файла
        schema:
          type: object
          properties:
            result:
              type: boolean
              example: false
            error_type:
              type: string
              example: "FileException"
            error_message:
              type: string
              example: "Max file size 10Mb"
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

    some_file = request.files["file"]

    validate_res = validate_file(some_file)

    if not validate_res.get("result"):
        return jsonify(validate_res), 400

    img_url = upload_file_to_supabase(file=some_file)

    new_media = Media(link=img_url)

    db.session.add(new_media)
    db.session.commit()

    return jsonify({"result": True, "media_id": new_media.id}), 201
