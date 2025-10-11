from flask import Blueprint, jsonify


users_bp = Blueprint('users', __name__)

@users_bp.route('/api/users/me', methods=['GET'])
def get_main_page():

    return jsonify({
        "result": "true",
        "user": {
            "id": 1,
            "name": "Paul",
            "followers": [
                {
                    "id": 2,
                    "name": "str"
                }
            ],
            "following": [
                {
                }
            ]
        }
    })