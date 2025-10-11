import os

from flask import Flask

from app.routes.homepage import hp_bp
from app.routes.tweets import tweets_bp
from app.routes.users import users_bp

def create_app(test_config=None):
    template_dir = os.path.join(os.path.abspath('app'), 'static')

    app = Flask(__name__, instance_relative_config=True,
                static_folder=template_dir, static_url_path='')



    if test_config:
        app.config.from_mapping(test_config)

    app.register_blueprint(hp_bp)
    app.register_blueprint(tweets_bp)
    app.register_blueprint(users_bp)

    return app
