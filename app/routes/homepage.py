import os

from flask import Blueprint, current_app, send_from_directory, jsonify

hp_bp = Blueprint('home_page', __name__)


@hp_bp.route('/hp', methods=['GET'])
def get_homepage():
    return send_from_directory(current_app.static_folder, 'index.html')


