"""Fabrique de l'application : charge le noyau puis chaque module activé."""
import json
import os

from flask import Flask
from flask.json.provider import DefaultJSONProvider
from app.core.json_utils import json_safe


class StrictJSONProvider(DefaultJSONProvider):
    """Always emit valid JSON, including on endpoints outside pipelines."""
    def dumps(self, obj, **kwargs):
        kwargs["allow_nan"] = False
        return super().dumps(json_safe(obj), **kwargs)


from app.core import db, security, tasks
from app.core.module_loader import load_modules


def create_app(config_object=None):
    app = Flask(__name__, template_folder="core/templates", static_folder="core/static")
    app.json = StrictJSONProvider(app)
    if config_object is None:
        from config import Config
        config_object = Config
    app.config.from_object(config_object)
    if app.config.get("DATABASE") and app.config["DATABASE"] != ":memory:":
        os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)

    db.init_app(app)
    security.init_app(app)
    tasks.init_app(app)
    app.jinja_env.filters["fromjson"] = lambda s: json.loads(s) if s else None

    from app.core.routes import bp as core_bp
    app.register_blueprint(core_bp)

    load_modules(app, app.config["ENABLED_MODULES"])
    return app
