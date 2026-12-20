"""Scénarios expérimentaux prédéfinis.

Chaque scénario est construit à partir du plant (horizon T = K·dt, référence r) pour rester
pertinent quel que soit le système, et déclare les indicateurs qu'il sert à mesurer.

POINT D'EXTENSION :

    @scenario("mon_scenario", "Libellé", "catégorie", measures=["iae", "recovery_time"],
              description="…")
    def mon_scenario(T, r, dt):
        return {"duration": T, "reference": r, "disturbances": [{"t": T / 2, "amplitude": 0.3}]}
"""
from app.core.registry import Registry

SCENARIOS = Registry("scénario")
CATEGORIES = {
    "suivi": "Suivi de consigne",
    "rejet": "Rejet de perturbation",
    "robustesse": "Robustesse au bruit",
    "pannes": "Tolérance aux pannes de CVM",
    "contraintes": "Contraintes des actionneurs",
    "stress": "Stress combiné",
}


class Scenario:
    def __init__(self, key, label, category, measures, description, build, repetitions=1):
        self.key, self.label, self.category, self.measures = key, label, category, measures
        self.description, self.build, self.repetitions = description, build, repetitions

    def definition(self, plant):
        T, r, dt = plant["steps"] * plant["dt"], plant["reference"], plant["dt"]
        d = {"reference": r, "duration": T, "noise": 0.0, "fail_mode": "hold", "sigma_limit": 50.0,
             "ref_steps": [], "disturbances": [], "failures": [], "repetitions": self.repetitions}
        d.update(self.build(T, r, dt))
        d["measures"] = list(self.measures)
        return d

    def describe(self):
        return {"key": self.key, "label": self.label, "category": self.category,
                "category_label": CATEGORIES.get(self.category, self.category), "measures": self.measures,
                "description": self.description, "repetitions": self.repetitions}


def scenario(key, label, category, measures, description, repetitions=1):
    def deco(fn):
        SCENARIOS.register(key, Scenario(key, label, category, measures, description, fn, repetitions))
        return fn
    return deco


def _amp(r):
    return max(abs(r), 0.5)


@scenario("step", "Échelon nominal", "suivi", ["rise_time", "overshoot", "settling", "iae"],
          "Atteindre la référence depuis le repos, sans perturbation : rapidité et dépassement.")
def step(T, r, dt):
    return {}


@scenario("staircase", "Paliers successifs", "suivi", ["iae", "ise", "steady_error"],
          "La référence passe à 1,5·ϑ puis à 0,5·ϑ : capacité à suivre une consigne qui change.")
def staircase(T, r, dt):
    return {"duration": 1.5 * T, "ref_steps": [{"t": T / 2, "value": 1.5 * r}, {"t": T, "value": 0.5 * r}]}


@scenario("disturbance", "Rejet de perturbation", "rejet", ["recovery_time", "peak_deviation", "iae_after"],
          "Un choc de −0,5 (relatif) frappe l'état à mi-parcours : vitesse et ampleur de la récupération.")
def disturbance(T, r, dt):
    return {"duration": 1.2 * T, "disturbances": [{"t": 0.6 * T, "amplitude": -0.5 * _amp(r)}]}


@scenario("noise", "Bruit capteurs élevé", "robustesse", ["ise", "chatter", "energy"],
          "Bruit de mesure à 10 % de la référence, 5 répétitions : la commande reste-t-elle calme ?",
          repetitions=5)
def noise(T, r, dt):
    return {"noise": 0.1 * _amp(r)}


@scenario("cvm_short", "Panne CVM courte (σ maintenue)", "pannes", ["failure_drift", "recovery_time", "iae_after"],
          "La CVM tombe pendant 10 % de l'horizon ; les actionneurs gardent la dernière commande.")
def cvm_short(T, r, dt):
    return {"failures": [{"t": 0.5 * T, "duration": 0.1 * T}], "fail_mode": "hold"}


@scenario("cvm_long_zero", "Panne CVM longue (σ = 0)", "pannes", ["failure_drift", "recovery_time", "iae_after"],
          "La CVM tombe pendant 25 % de l'horizon et les actionneurs se coupent : le cas le plus sévère.")
def cvm_long_zero(T, r, dt):
    return {"duration": 1.3 * T, "failures": [{"t": 0.4 * T, "duration": 0.25 * T}], "fail_mode": "zero"}


@scenario("cvm_repeated", "Pannes CVM répétées", "pannes", ["failure_drift", "iae", "chatter"],
          "Trois coupures brèves (5 % de l'horizon chacune) : la loi encaisse-t-elle des reprises répétées ?")
def cvm_repeated(T, r, dt):
    return {"failures": [{"t": f * T, "duration": 0.05 * T} for f in (0.3, 0.55, 0.8)], "fail_mode": "hold"}


@scenario("saturation", "Saturation sévère", "contraintes", ["settling", "overshoot", "peak_sigma"],
          "Les actionneurs sont limités à |σ| ≤ 2 : la loi reste-t-elle stable et sans dépassement ?")
def saturation(T, r, dt):
    return {"duration": 1.5 * T, "sigma_limit": 2.0}


@scenario("stress", "Stress combiné", "stress", ["iae", "peak_deviation", "failure_drift", "chatter"],
          "Bruit, changement de consigne, choc et panne de CVM dans le même essai, 3 répétitions.",
          repetitions=3)
def stress(T, r, dt):
    return {"duration": 1.5 * T, "noise": 0.05 * _amp(r), "ref_steps": [{"t": 0.4 * T, "value": 1.3 * r}],
            "disturbances": [{"t": 0.8 * T, "amplitude": -0.4 * _amp(r)}],
            "failures": [{"t": 1.1 * T, "duration": 0.1 * T}], "fail_mode": "hold"}
