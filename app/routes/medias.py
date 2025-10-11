from flask import Blueprint, jsonify, request


medias_bp = Blueprint("medias", __name__)

# Нужно настроить конфигурацию загрузки файлов!!!!
@medias_bp.route('/api/medias', methods=["POST"])
def loading_images():
    image = request.files['file']

    # Идёт загрузка в БД и возврат id медиа

    return jsonify(
        {
            "result": True,
            "media_id": int
        }
    )
