from flask import Blueprint, current_app, g, render_template

from app.core.module_loader import get_modules
from app.core.security import login_required

bp = Blueprint("core", __name__)


@bp.app_context_processor
def inject_nav():
    items = []
    for mod in get_modules(current_app).values():
        for entry in mod.nav:
            label, endpoint, admin_only = entry[:3]
            items.append({"label": label, "endpoint": endpoint, "admin_only": admin_only,
                          "group": entry[3] if len(entry) > 3 else None, "weight": getattr(mod, "nav_weight", 50)})
    items.sort(key=lambda i: i["weight"])
    groups = {}
    for i in items:
        if i["group"]:
            groups.setdefault(i["group"], []).append(i)
    return {"nav_items": [i for i in items if not i["group"]], "nav_groups": groups}


@bp.route("/")
@login_required
def index():
    cards = []
    for mod in get_modules(current_app).values():
        card = mod.dashboard_card(g.user)
        if card:
            cards.append(card)
    return render_template("index.html", cards=cards, modules=get_modules(current_app))
