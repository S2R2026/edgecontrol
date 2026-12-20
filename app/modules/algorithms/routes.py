from flask import Blueprint, render_template

from app.core.security import login_required
from .base import ALGORITHMS

bp = Blueprint("algorithms", __name__, template_folder="templates")


@bp.route("/")
@login_required
def index():
    return render_template("algorithms/index.html",
                           algos=[(name, cls.describe()) for name, cls in ALGORITHMS.items()])
