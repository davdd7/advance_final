import os
from typing import Dict

from flasgger import Swagger
from flask import Flask

from app.db_models.models import db
from app.db_models.starter_db_data import create_temp_dev_data
from app.routes.homepage import hp_bp
from app.routes.medias import medias_bp
from app.routes.tweets import tweets_bp
from app.routes.users import users_bp

base_dir = os.path.abspath(os.path.dirname(__file__))

template_dir = os.path.join(os.path.abspath("app"), "static")


def create_app(test_config: Dict = None) -> Flask:

    app = Flask(
        __name__,
        instance_relative_config=True,
        static_folder=template_dir,
        static_url_path="",
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.from_mapping(test_config)
    elif os.getenv("FLASK_ENV") == "development":
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///twitter.db"

    else:
        app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")

    db.init_app(app)
    swagger = Swagger(app)  # noqa

    app.register_blueprint(hp_bp)
    app.register_blueprint(tweets_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(medias_bp)

    with app.app_context():
        if os.getenv("FLASK_ENV") == "development":
            db.drop_all()
            db.create_all()
            create_temp_dev_data()
        else:
            from sqlalchemy import inspect

            inspector = inspect(db.engine)

            if not inspector.get_table_names():
                db.create_all()

                create_temp_dev_data()  # -- ЭТО ДЛЯ ПРОВЕРКИ БД

    return app
