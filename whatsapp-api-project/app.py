import os
from flask import Flask
from flask_login import LoginManager
from config import config
from models import db
from services.user_service import user_service


def create_app(config_name=None):
    app = Flask(__name__)
    cn = config_name or os.getenv("FLASK_ENV", "default")
    app.config.from_object(config[cn])
    db.init_app(app)
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "请先登录以访问此页面。"

    @login_manager.user_loader
    def load_user(user_id):
        return user_service.get_user_by_id(int(user_id))

    from auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix="/auth")
    from main import main as main_blueprint
    app.register_blueprint(main_blueprint)

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True, host="0.0.0.0", port=5000)

