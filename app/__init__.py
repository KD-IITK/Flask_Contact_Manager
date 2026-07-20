from flask import Flask, render_template
from .config import Config
from .extensions import db, csrf
import os
from flask_wtf.csrf import generate_csrf, CSRFError

def create_app(config_class: type = Config):
    app = Flask(
        __name__,
        instance_relative_config=True,
        template_folder="../templates",
        static_folder="../static"
    )
    app.config.from_object(config_class)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)

    app.jinja_env.globals['csrf_token'] = generate_csrf
    
    @app.errorhandler(CSRFError)
    def handle_csrf_error(e):
        return render_template("csrf_error.html", reason=e.description), 400
    
    from .routes import bp
    app.register_blueprint(bp)

    from .cli import register_cli
    register_cli(app)

    return app