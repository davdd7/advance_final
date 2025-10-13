from flask import Blueprint, current_app, send_from_directory, jsonify

hp_bp = Blueprint('home_page', __name__)


@hp_bp.route('/twitter-like', methods=['GET'])
def get_homepage():
    return send_from_directory(current_app.static_folder, 'index.html')


