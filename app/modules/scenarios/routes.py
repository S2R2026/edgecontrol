import csv
import io
import json

from flask import Blueprint, Response, abort, current_app, flash, g, jsonify, redirect, render_template, request, url_for

from app.core import tasks
from app.core.security import can_access, login_required
from app.modules.control_law import ParseError, parse
from app.modules.plants import repository as plants_repo
from app.modules.simulator import services as sim
from . import repository as repo
from .catalog import CATEGORIES, SCENARIOS
from .engine import run_campaign
from .metrics import describe as metric_info

bp = Blueprint("scenarios", __name__, template_folder="templates")
MAX_STEPS = 20000


class ScenarioError(ValueError):
    pass


def _num(v, default, lo, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    return min(max(v, lo), hi)


def clean_definition(raw, dt=0.05, owner_id=None):
    """Normalise une définition de scénario (formulaire, simulateur ou API)."""
    duration = _num(raw.get("duration"), 10.0, 0.1, 1e5)
    if duration / dt > MAX_STEPS:
        raise ScenarioError(f"Scénario trop long : {int(duration / dt)} pas (max {MAX_STEPS}).")
    events = lambda key, cols: [{c: _num(it.get(c), 0.0, -1e6, 1e6) for c in cols}
                                for it in (raw.get(key) or [])[:50] if isinstance(it, dict)]
    info = metric_info(owner_id)
    measures = [m for m in (raw.get("measures") or []) if m in info] or ["iae", "ise"]
    return {
        "duration": duration, "reference": _num(raw.get("reference"), 1.0, -1e6, 1e6),
        "noise": _num(raw.get("noise"), 0.0, 0, 1e3), "sigma_limit": _num(raw.get("sigma_limit"), 50.0, 0.01, 1e6),
        "fail_mode": raw.get("fail_mode") if raw.get("fail_mode") in ("hold", "zero") else "hold",
        "repetitions": int(_num(raw.get("repetitions"), 1, 1, 20)),
        "ref_steps": events("ref_steps", ("t", "value")),
        "disturbances": events("disturbances", ("t", "amplitude")),
        "failures": [f for f in events("failures", ("t", "duration")) if f["duration"] > 0],
        "measures": measures,
    }


def _lines(text, cols):
    out = []
    for i, line in enumerate(l for l in (text or "").splitlines() if l.strip()):
        parts = line.replace(";", " ").replace(",", " ").split()
        if len(parts) != len(cols):
            raise ScenarioError(f"Ligne « {line} » : attendu {len(cols)} nombres ({', '.join(cols)})")
        out.append(dict(zip(cols, parts)))
    return out


def scenario_options(plant, owner_id):
    """Scénarios prédéfinis (instanciés pour le plant) + scénarios de l'utilisateur."""
    out = [{"id": k, "label": s.label, "category": s.category, "description": s.description,
            "measures": s.measures, "definition": s.definition(plant)} for k, s in SCENARIOS.items()]
    for r in repo.list_scenarios(owner_id):
        d = json.loads(r["definition"])
        out.append({"id": f"user:{r['id']}", "label": r["name"], "category": "personnalisé",
                    "description": r["description"] or "", "measures": d["measures"], "definition": d})
    return out


def _owned_campaign(cid):
    c = repo.get_campaign(cid)
    if c is None:
        abort(404)
    if not can_access(c["owner_id"]):
        abort(403)
    return c


# ---------------------------------------------------------------- pages
@bp.route("/")
@login_required
def index():
    plants = plants_repo.list_for(g.user)
    plant_id = request.args.get("plant_id", type=int) or (plants[0]["id"] if plants else None)
    plant = plants_repo.get(plant_id) if plant_id else None
    if plant is not None and not can_access(plant["owner_id"]):
        abort(403)
    return render_template(
        "scenarios/index.html", plants=plants, plant=plant,
        catalog=[s.describe() for _, s in SCENARIOS.items()], categories=CATEGORIES,
        options=scenario_options(plant, g.user["id"]) if plant else [],
        my_scenarios=repo.list_scenarios(g.user["id"]), campaigns=repo.list_campaigns(g.user),
        library=sim.law_library(g.user, plant_id) if plant else [], metric_info=metric_info(g.user["id"]),
    )


@bp.route("/save", methods=["POST"])
@login_required
def save():
    f = request.form
    try:
        raw = {k: f.get(k) for k in ("duration", "reference", "noise", "sigma_limit", "fail_mode", "repetitions")}
        raw["ref_steps"] = _lines(f.get("ref_steps"), ("t", "value"))
        raw["disturbances"] = _lines(f.get("disturbances"), ("t", "amplitude"))
        raw["failures"] = _lines(f.get("failures"), ("t", "duration"))
        raw["measures"] = f.getlist("measures")
        repo.save_scenario(g.user["id"], (f.get("name") or "Mon scénario")[:80], (f.get("description") or "")[:300],
                           clean_definition(raw, owner_id=g.user["id"]))
        flash("Scénario enregistré.", "success")
    except ScenarioError as e:
        flash(str(e), "danger")
    return redirect(url_for("scenarios.index", plant_id=f.get("plant_id")))


@bp.route("/<int:sid>/delete", methods=["POST"])
@login_required
def delete(sid):
    s = repo.get_scenario(sid)
    if s is None or s["owner_id"] != g.user["id"]:
        abort(404)
    repo.delete_scenario(sid)
    flash("Scénario supprimé.", "success")
    return redirect(url_for("scenarios.index"))


# ---------------------------------------------------------------- API (utilisée par le simulateur)
@bp.route("/api/list")
@login_required
def api_list():
    plant = plants_repo.get(request.args.get("plant_id", type=int) or 0)
    if plant is None or not can_access(plant["owner_id"]):
        return jsonify({"scenarios": []})
    return jsonify({"scenarios": scenario_options(plant, g.user["id"])})


@bp.route("/api/save", methods=["POST"])
@login_required
def api_save():
    data = request.get_json(force=True) or {}
    try:
        sid = repo.save_scenario(g.user["id"], (data.get("name") or "Scénario du simulateur")[:80],
                                 (data.get("description") or "")[:300], clean_definition(data.get("scenario") or {}, owner_id=g.user["id"]))
    except ScenarioError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"id": f"user:{sid}"})


# ---------------------------------------------------------------- campagnes
@bp.route("/campaigns/new", methods=["POST"])
@login_required
def campaign_new():
    f = request.form
    plant = plants_repo.get(f.get("plant_id", type=int) or 0)
    if plant is None or not can_access(plant["owner_id"]):
        abort(403)
    try:
        laws = []
        for src in f.getlist("laws"):
            node, label = sim.resolve_law(src)
            laws.append({"label": label, "source": src, "tree": node.to_dict() if node else None})
        for i in (1, 2, 3):
            expr = (f.get(f"expr{i}") or "").strip()
            if expr:
                try:
                    laws.append({"label": f"Loi saisie {i}", "source": "expr", "expression": expr,
                                 "tree": parse(expr).to_dict()})
                except ParseError as e:
                    raise ScenarioError(f"Loi saisie {i} : {e}")
        if not 1 <= len(laws) <= 8:
            raise ScenarioError("Choisissez entre 1 et 8 lois.")
        options = {o["id"]: o for o in scenario_options(plant, g.user["id"])}
        chosen = [options[k] for k in f.getlist("scenarios") if k in options]
        if not 1 <= len(chosen) <= 15:
            raise ScenarioError("Choisissez entre 1 et 15 scénarios.")
        scenarios = [{"id": o["id"], "label": o["label"], "category": o["category"], "measures": o["measures"],
                      "definition": clean_definition(o["definition"], plant["dt"], g.user["id"])} for o in chosen]
        rep_override = f.get("repetitions", type=int)
        if rep_override:
            for s in scenarios:
                s["definition"]["repetitions"] = max(1, min(rep_override, 20))
        definition = {"laws": laws, "scenarios": scenarios, "epsilon": float(f.get("epsilon") or 0.01)}
    except (ScenarioError, Exception) as e:  # noqa: BLE001 — sim.SimError, valeurs invalides
        flash(str(e), "danger")
        return redirect(url_for("scenarios.index", plant_id=plant["id"]))
    cid = repo.create_campaign(g.user["id"], plant["id"], (f.get("name") or "Campagne")[:100], definition)
    tasks.submit(current_app._get_current_object(), run_campaign, cid)
    return redirect(url_for("scenarios.campaign", cid=cid))


@bp.route("/campaigns/<int:cid>")
@login_required
def campaign(cid):
    c = _owned_campaign(cid)
    return render_template("scenarios/campaign.html", c=c, definition=json.loads(c["definition"]),
                           categories=CATEGORIES)


@bp.route("/campaigns/<int:cid>/data")
@login_required
def campaign_data(cid):
    c = _owned_campaign(cid)
    return jsonify({"status": c["status"], "progress": c["progress"], "total": c["total"], "error": c["error"],
                    "results": json.loads(c["results"]) if c["results"] else None})


@bp.route("/campaigns/<int:cid>/delete", methods=["POST"])
@login_required
def campaign_delete(cid):
    c = _owned_campaign(cid)
    if c["status"] in ("queued", "running"):
        flash("Campagne en cours.", "warning")
        return redirect(url_for("scenarios.campaign", cid=cid))
    repo.delete_campaign(cid)
    flash("Campagne supprimée.", "success")
    return redirect(url_for("scenarios.index"))


@bp.route("/campaigns/<int:cid>/export.csv")
@login_required
def campaign_csv(cid):
    c = _owned_campaign(cid)
    if not c["results"]:
        abort(404)
    d, res = json.loads(c["definition"]), json.loads(c["results"])
    keys = list(res["metric_info"].keys())
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["loi", "scenario", "score", "divergences", "repetitions", "theta"] + keys + [f"{k}_ecart_type" for k in keys])
    for li, law in enumerate(d["laws"]):
        for si, sc in enumerate(d["scenarios"]):
            cell = res["cells"][f"{li}|{si}"]
            w.writerow([law["label"], sc["label"], cell["score"], cell["diverged"], cell["runs"], cell["theta"]]
                       + [cell["metrics"].get(k) for k in keys] + [cell["std"].get(k) for k in keys])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=campagne_{cid}.csv"})
