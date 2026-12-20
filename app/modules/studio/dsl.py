"""Langage de scénario du Studio : texte lisible ⇄ définition de scénario.

Exemple :

    # Panne longue au milieu d'un échelon
    durée 20 s
    référence 1
    bruit 0.02
    saturation 50
    panne σ zéro            # ou « panne σ maintenue »
    répétitions 3
    mesures iae, recovery_time

    à 5 s : consigne 1.5
    à 8 s : choc -0.5
    à 12 s : panne 2 s

Règles : une instruction par ligne, « # » commence un commentaire, la casse et les accents
sont indifférents (duree = durée), « s » est facultatif après un nombre, la virgule décimale
est acceptée. `parse` renvoie (définition, erreurs) ; chaque erreur porte son numéro de ligne.
La définition produite a la même forme que celle des scénarios enregistrés
(`scenarios.routes.clean_definition` la valide de nouveau à l'enregistrement).
"""
import re
import unicodedata

DEFAULTS = {"duration": 10.0, "reference": 1.0, "noise": 0.0, "sigma_limit": 50.0, "fail_mode": "hold",
            "repetitions": 1, "ref_steps": [], "disturbances": [], "failures": [], "measures": []}
MAX_EVENTS = 50
_NUM = r"(-?\d+(?:[.,]\d+)?(?:e-?\d+)?)"


def _norm(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return text.lower().strip()


def _num(s):
    return float(s.replace(",", "."))


# mot-clé normalisé → clé de la définition
SETTINGS = {
    "duree": "duration", "duration": "duration",
    "reference": "reference", "consigne": "reference", "ref": "reference",
    "bruit": "noise", "noise": "noise",
    "saturation": "sigma_limit", "sigma max": "sigma_limit", "limite": "sigma_limit",
    "repetitions": "repetitions", "repetition": "repetitions",
}
EVENTS = {
    "consigne": "ref_steps", "reference": "ref_steps", "ref": "ref_steps",
    "choc": "disturbances", "perturbation": "disturbances", "impulsion": "disturbances",
    "panne": "failures", "coupure": "failures",
}
RE_EVENT = re.compile(r"^(?:a|at|t\s*=)\s*" + _NUM + r"\s*s?\s*:?\s*([a-z ]+?)\s*" + _NUM + r"\s*s?$")
RE_SETTING = re.compile(r"^([a-z ]+?)\s*[:=]?\s*" + _NUM + r"\s*s?$")
RE_FAILMODE = re.compile(r"^panne\s*(?:sigma|s)?\s*[:=]?\s*(maintenue|maintien|hold|zero|0|coupee|nulle)$")
RE_MEASURES = re.compile(r"^(?:mesures|indicateurs|measures)\s*[:=]?\s*(.+)$")


def parse(text, known_measures=None):
    """Texte → (définition, [{line, message}])."""
    d = {k: (list(v) if isinstance(v, list) else v) for k, v in DEFAULTS.items()}
    errors = []
    for n, raw in enumerate((text or "").splitlines(), start=1):
        line = raw.split("#", 1)[0]
        if not line.strip():
            continue
        s = _norm(line).replace("σ", "sigma")
        s = re.sub(r"\s+", " ", s)
        m = RE_EVENT.match(s)
        if m:
            t, word, val = _num(m.group(1)), m.group(2).strip(), _num(m.group(3))
            key = EVENTS.get(word)
            if key is None:
                errors.append({"line": n, "message": f"Événement inconnu « {word} » (consigne, choc ou panne)"})
            elif t < 0:
                errors.append({"line": n, "message": "L'instant doit être positif"})
            elif len(d[key]) >= MAX_EVENTS:
                errors.append({"line": n, "message": f"{MAX_EVENTS} événements de ce type au maximum"})
            elif key == "failures" and val <= 0:
                errors.append({"line": n, "message": "La durée d'une panne doit être positive"})
            else:
                col = {"ref_steps": "value", "disturbances": "amplitude", "failures": "duration"}[key]
                d[key].append({"t": t, col: val})
            continue
        m = RE_FAILMODE.match(s)
        if m:
            d["fail_mode"] = "hold" if m.group(1) in ("maintenue", "maintien", "hold") else "zero"
            continue
        m = RE_MEASURES.match(s)
        if m:
            names = [x.strip() for x in re.split(r"[,; ]+", m.group(1)) if x.strip()]
            bad = [x for x in names if known_measures is not None and x not in known_measures]
            if bad:
                errors.append({"line": n, "message": f"Indicateur(s) inconnu(s) : {', '.join(bad)}"})
            d["measures"] = [x for x in names if x not in bad]
            continue
        m = RE_SETTING.match(s)
        if m and m.group(1).strip() in SETTINGS:
            key, val = SETTINGS[m.group(1).strip()], _num(m.group(2))
            if key in ("duration", "sigma_limit") and val <= 0:
                errors.append({"line": n, "message": "La valeur doit être positive"})
            elif key == "noise" and val < 0:
                errors.append({"line": n, "message": "Le bruit ne peut pas être négatif"})
            elif key == "repetitions":
                d[key] = int(min(max(val, 1), 20))
            else:
                d[key] = val
            continue
        errors.append({"line": n, "message": f"Instruction non reconnue : « {line.strip()[:60]} »"})
    for key in ("ref_steps", "disturbances", "failures"):
        d[key].sort(key=lambda e: e["t"])
        for e in d[key]:
            if e["t"] > d["duration"]:
                errors.append({"line": None, "message": f"Un événement à {e['t']:g} s dépasse la durée ({d['duration']:g} s)"})
                break
    return d, errors


def _g(v):
    return f"{float(v):g}"


def format(d):  # noqa: A001 — nom symétrique de parse
    """Définition → texte (forme canonique, utilisée quand on édite visuellement)."""
    d = {**DEFAULTS, **(d or {})}
    lines = [f"durée {_g(d['duration'])} s", f"référence {_g(d['reference'])}"]
    if d.get("noise"):
        lines.append(f"bruit {_g(d['noise'])}")
    if float(d.get("sigma_limit", 50)) != 50:
        lines.append(f"saturation {_g(d['sigma_limit'])}")
    if d.get("fail_mode") == "zero":
        lines.append("panne σ zéro")
    if int(d.get("repetitions", 1)) > 1:
        lines.append(f"répétitions {int(d['repetitions'])}")
    if d.get("measures"):
        lines.append("mesures " + ", ".join(d["measures"]))
    events = [(e["t"], f"consigne {_g(e['value'])}") for e in d.get("ref_steps", [])] + \
             [(e["t"], f"choc {_g(e['amplitude'])}") for e in d.get("disturbances", [])] + \
             [(e["t"], f"panne {_g(e['duration'])} s") for e in d.get("failures", [])]
    if events:
        lines.append("")
        lines += [f"à {_g(t)} s : {txt}" for t, txt in sorted(events, key=lambda x: x[0])]
    return "\n".join(lines) + "\n"
