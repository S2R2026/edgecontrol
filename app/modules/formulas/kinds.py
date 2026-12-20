"""Les cinq types de formules : validation du texte saisi et construction de l'objet utilisable.

Chaque type définit :
    fields        champs du formulaire (texte brut saisi par l'utilisateur)
    variables     noms utilisables dans les expressions
    validate(raw) -> spec   (dict JSON propre ; lève FormulaError avec un message clair)
    summary(spec) -> str    (une ligne pour les listes)

et le module services.py transforme une spec en objet : loi (Node), fonction de coût,
classe de dynamique, fonction d'indicateur, classe d'actionneur.
"""
import re

from app.modules.control_law import ParseError, parse
from .expr import FUNCTIONS, FormulaError, check

NAME_RE = re.compile(r"^[a-z][a-z0-9_]{0,15}$")
PARAM_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,15}$")   # paramètres : la casse est conservée (A ≠ a)
STATE_VARS = [f"a{i}" for i in range(4)]
RESERVED = set(FUNCTIONS) | {"pi", "e", "s", "u", "y", "t", "dt", "ref", "down", "ie", "de"} | {f"a{i}" for i in range(10)}
AGGREGATES = {"mean": "moyenne", "integral": "intégrale ∫·dt", "sum": "somme", "max": "maximum", "min": "minimum",
              "max_abs": "maximum de |·|", "rms": "valeur efficace (RMS)", "final": "valeur finale"}
WINDOWS = {"all": "toute la durée", "after_event": "après le premier événement (choc ou fin de panne)",
           "during_failure": "pendant les pannes de CVM", "steady": "dernier quart de l'essai"}
VISUALS = ["gauge", "tank", "cart", "heater", "beam"]


def _params(text):
    """Lignes « nom = valeur » → {nom: valeur}."""
    out = {}
    for n, line in enumerate((text or "").splitlines(), 1):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*[=:]?\s*(-?[\d.]+(?:e-?\d+)?)$", line)
        if not m:
            raise FormulaError(f"Paramètres, ligne {n} : écrivez « nom = valeur »")
        name, val = m.group(1), float(m.group(2))
        if not PARAM_RE.match(name) or name in RESERVED:
            raise FormulaError(f"Paramètres, ligne {n} : « {name} » est un nom réservé ou invalide")
        out[name] = val
    if len(out) > 12:
        raise FormulaError("12 paramètres au maximum")
    return out


def _floats(text, label):
    vals = [v for v in re.split(r"[,;\s]+", (text or "").strip()) if v]
    try:
        return [float(v) for v in vals]
    except ValueError:
        raise FormulaError(f"{label} : liste de nombres séparés par des virgules")


class Kind:
    key = label = description = ""
    fields = []          # [(nom, libellé, type: text|textarea|choice, choix ou None, aide)]
    variables = []

    def validate(self, raw):
        raise NotImplementedError

    def summary(self, spec):
        return ""


class LawKind(Kind):
    key, label = "law", "Loi de commande"
    description = "σ = C(α) : une expression des mesures, utilisable partout où l'on choisit une loi (simulateur, campagnes, graine des algorithmes)."
    fields = [("expr", "Loi σ =", "text", None, "variables e (erreur ϑ − α0), ie (∫e), de (de/dt), a0…a9 ; fonctions sin cos exp log tan")]
    variables = ["e", "ie", "de"] + [f"a{i}" for i in range(10)]

    def validate(self, raw):
        try:
            node = parse(raw.get("expr", ""))
        except ParseError as e:
            raise FormulaError(f"Loi invalide : {e}")
        return {"expr": raw["expr"].strip(), "tree": node.to_dict()}

    def summary(self, spec):
        return "σ = " + spec["expr"]


class CostKind(Kind):
    key, label = "cost", "Fonction de coût θ"
    description = "θ = moyenne(θα) + ε · moyenne(θσ), calculée sur l'horizon K. Remplace « quadratique », « absolue » ou « ITAE » dans les expériences et pipelines."
    fields = [("theta_alpha", "Terme de suivi θα (par pas)", "text", None, "variables e, y (= α0), ref, s (commande), t, a0…a3"),
              ("theta_sigma", "Terme d'actionnement θσ (par pas)", "text", None, "mêmes variables ; multiplié par ε")]
    variables = ["e", "y", "ref", "s", "t"] + STATE_VARS

    def validate(self, raw):
        out = {}
        for f in ("theta_alpha", "theta_sigma"):
            check(raw.get(f, ""), self.variables)
            out[f] = raw[f].strip()
        return out

    def summary(self, spec):
        return f"θα = {spec['theta_alpha']} ; θσ = {spec['theta_sigma']}"


class DynamicsKind(Kind):
    key, label = "dynamics", "Dynamique de plant"
    description = "dα/dt = f(α, σ) : une équation par variable d'état. Devient un type de plant choisissable à l'enregistrement."
    fields = [("equations", "Équations (une par état)", "textarea", None, "a0' = …, a1' = … ; variables a0…a3, s (entrée du plant après actionneurs), t, et vos paramètres"),
              ("params", "Paramètres (nom = valeur)", "textarea", None, "valeurs par défaut, modifiables plant par plant"),
              ("states", "Noms des états", "text", None, "ex. position, vitesse (facultatif)"),
              ("initial", "État initial", "text", None, "ex. 0, 0 (facultatif)"),
              ("bounds", "Bornes", "textarea", None, "ex. a0 >= 0 (facultatif, une par ligne)"),
              ("visual", "Rendu dans la scène animée", "choice", VISUALS, "")]
    variables = STATE_VARS + ["s", "t"]

    def validate(self, raw):
        params = _params(raw.get("params"))
        eqs = {}
        for n, line in enumerate((raw.get("equations") or "").splitlines(), 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            m = re.match(r"^(?:d\s*\(?\s*)?a(\d)\s*\)?\s*(?:'|/\s*dt)?\s*=\s*(.+)$", line)
            if not m:
                raise FormulaError(f"Équations, ligne {n} : écrivez « a0' = expression »")
            i = int(m.group(1))
            if i in eqs:
                raise FormulaError(f"Équations : a{i}' défini deux fois")
            eqs[i] = m.group(2).strip()
        if not eqs:
            raise FormulaError("Au moins une équation")
        n_states = max(eqs) + 1
        if n_states > 4 or sorted(eqs) != list(range(n_states)):
            raise FormulaError("Les états doivent être a0, a1, … consécutifs (4 au maximum)")
        allowed = [f"a{i}" for i in range(n_states)] + ["s", "t"] + list(params)
        for i in range(n_states):
            try:
                check(eqs[i], allowed)
            except FormulaError as e:
                raise FormulaError(f"a{i}' : {e}")
        labels = [x.strip() for x in (raw.get("states") or "").split(",") if x.strip()][:n_states]
        labels += [f"α{i}" for i in range(len(labels), n_states)]
        init = _floats(raw.get("initial"), "État initial")
        if init and len(init) != n_states:
            raise FormulaError(f"État initial : {n_states} valeur(s) attendue(s)")
        bounds = {}
        for n, line in enumerate((raw.get("bounds") or "").splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            m = re.match(r"^a(\d)\s*(>=|<=)\s*(-?[\d.]+(?:e-?\d+)?)$", line)
            if not m or int(m.group(1)) >= n_states:
                raise FormulaError(f"Bornes, ligne {n} : écrivez « a0 >= 0 » ou « a1 <= 10 »")
            b = bounds.setdefault(m.group(1), [None, None])
            b[0 if m.group(2) == ">=" else 1] = float(m.group(3))
        visual = raw.get("visual") if raw.get("visual") in VISUALS else "gauge"
        return {"equations": [eqs[i] for i in range(n_states)], "params": params, "states": labels,
                "initial": init or [0.0] * n_states, "bounds": bounds, "visual": visual}

    def summary(self, spec):
        return " ; ".join(f"a{i}' = {e}" for i, e in enumerate(spec["equations"]))


class MetricKind(Kind):
    key, label = "metric", "Indicateur"
    description = "Une valeur par pas, agrégée sur une fenêtre de l'essai. Choisissable dans les scénarios, les campagnes et le simulateur."
    fields = [("expr", "Valeur par pas", "text", None, "variables e, y (= α0), ref, s (commande), u (entrée appliquée), t, dt, down (1 si CVM en panne), a0…a3"),
              ("aggregate", "Agrégation", "choice", list(AGGREGATES), ""),
              ("window", "Fenêtre", "choice", list(WINDOWS), ""),
              ("better", "Sens", "choice", ["lower", "higher"], "lower = plus petit est meilleur"),
              ("unit", "Unité", "text", None, "facultatif, ex. s ou %")]
    variables = ["e", "y", "ref", "s", "u", "t", "dt", "down"] + STATE_VARS

    def validate(self, raw):
        check(raw.get("expr", ""), self.variables)
        agg = raw.get("aggregate") if raw.get("aggregate") in AGGREGATES else "mean"
        win = raw.get("window") if raw.get("window") in WINDOWS else "all"
        better = "higher" if raw.get("better") == "higher" else "lower"
        return {"expr": raw["expr"].strip(), "aggregate": agg, "window": win, "better": better,
                "unit": (raw.get("unit") or "").strip()[:12]}

    def summary(self, spec):
        return f"{AGGREGATES[spec['aggregate']]} de {spec['expr']} — {WINDOWS[spec['window']]}" + \
            (" (plus haut = mieux)" if spec["better"] == "higher" else "")


class ActuatorKind(Kind):
    key, label = "actuator", "Actionneur"
    description = "Sortie de l'actionneur à chaque pas, en fonction de la commande reçue u et de sa sortie précédente y. S'ajoute à la chaîne d'actionneurs d'un plant."
    fields = [("expr", "Sortie y(t) =", "text", None, "variables u (commande reçue), y (sortie précédente), dt, t, et vos paramètres"),
              ("params", "Paramètres (nom = valeur)", "textarea", None, "valeurs par défaut, modifiables dans la chaîne de chaque plant")]
    variables = ["u", "y", "dt", "t"]

    def validate(self, raw):
        params = _params(raw.get("params"))
        check(raw.get("expr", ""), self.variables + list(params))
        return {"expr": raw["expr"].strip(), "params": params}

    def summary(self, spec):
        return "y = " + spec["expr"]


KINDS = {k.key: k for k in (LawKind(), CostKind(), DynamicsKind(), MetricKind(), ActuatorKind())}
