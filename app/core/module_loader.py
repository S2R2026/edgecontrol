"""Chargement dynamique des modules listés dans la configuration."""
import importlib

from app.core import db
from app.core.module_base import BaseModule


class ModuleError(RuntimeError):
    pass


def load_modules(app, names):
    loaded = {}
    for name in names:
        pkg = importlib.import_module(f"app.modules.{name}")
        mod = getattr(pkg, "module", None)
        if not isinstance(mod, BaseModule):
            raise ModuleError(f"app.modules.{name} doit exposer `module = <BaseModule>`")
        missing = [r for r in mod.requires if r not in loaded]
        if missing:
            raise ModuleError(f"Le module '{name}' requiert {missing} (à charger avant lui)")

        if mod.schema:
            db.register_schema(mod.schema)
        bp = mod.blueprint()
        if bp is not None:
            app.register_blueprint(bp, url_prefix=mod.url_prefix)
        mod.init_app(app)
        loaded[name] = mod

    app.extensions["edge_modules"] = loaded
    db.init_schemas(app)
    with app.app_context():
        for mod in loaded.values():
            mod.on_startup(app)
    return loaded


def get_modules(app):
    return app.extensions.get("edge_modules", {})
