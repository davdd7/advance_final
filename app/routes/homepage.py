from flask import Blueprint, current_app, send_from_directory, jsonify

hp_bp = Blueprint('home_page', __name__)


@hp_bp.route('/', methods=['GET'])
def get_homepage():
    """
    Получение базовой страницы
    ---
    tags:
      - Main page
    response:
      200:
        description: Отдача базовой страницы
    """
    return send_from_directory(current_app.static_folder, 'index.html'), 200


