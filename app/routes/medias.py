from flask import Blueprint, jsonify, request

from app.services.media_func import upload_file_to_supabase
from app.services.api_jobs import check_api
from app.db_models.models import Media, db

medias_bp = Blueprint("medias", __name__)


@medias_bp.route('/api/medias', methods=["POST"])
@check_api
def loading_images(user):
    """
    Загрузка медиа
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
    """

    some_file = request.files['file']

    img_url = upload_file_to_supabase(file=some_file)

    new_media = Media(link=img_url)

    db.session.add(new_media)
    db.session.commit()

    print("Медиа создался: id {}\nurl: {}".format(new_media.id, new_media.link))

    return jsonify(
        {
            "result": True,
            "media_id": new_media.id
        }
    ), 201
