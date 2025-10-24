from flask import Blueprint, jsonify, request

from app.services.media_func import upload_file_to_supabase
from app.services.api_jobs import check_api
from app.db_models.models import Media, db

medias_bp = Blueprint("medias", __name__)

# Нужно настроить конфигурацию загрузки файлов!!!!
@medias_bp.route('/api/medias', methods=["POST"])
def loading_images():
    user = check_api()
    if not user:
        return jsonify(
            {
                "result": False,
                "error_type": "Доступ к серверу недоступен",
                "error_message": "Пользователь не верифицирован"
            }
        )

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
    )
