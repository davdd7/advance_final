import os

from flask import Flask
from flasgger import Swagger

from app.routes.homepage import hp_bp
from app.routes.tweets import tweets_bp
from app.routes.users import users_bp
from app.routes.medias import medias_bp
from app.db_models.models import db

base_dir = os.path.abspath(os.path.dirname(__file__))

def create_app(test_config=None):
    template_dir = os.path.join(os.path.abspath('app'), 'static')

    db_dir = os.path.join(base_dir, "db")
    os.makedirs(db_dir, exist_ok=True)

    db_path = os.path.join(db_dir, "twitter.db")

    app = Flask(__name__, instance_relative_config=True,
                static_folder=template_dir, static_url_path='')



    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///{}".format(db_path)
    app.config["SQLALCHEMY_TRACK_MODIFICATION"] = False

    swagger = Swagger(app)

    if test_config:
        app.config.from_mapping(test_config)

    app.register_blueprint(hp_bp)
    app.register_blueprint(tweets_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(medias_bp)

    db.init_app(app)

    # ДЛЯ РАЗРАБОТКИ. ПОЗЖЕ ИСПРАВИТЬ!
    with app.app_context():
        from app.db_models.starter_db_data import data_list
        db.drop_all()
        db.create_all()
        db.session.add_all(data_list)
        db.session.commit()

    return app
