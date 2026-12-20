from dataclasses import asdict, dataclass, fields


@dataclass
class GPConfig:
    pop_size: int = 40              # p_size
    max_generations: int = 30
    init_depth: int = 4             # profondeur max de la population initiale
    max_depth: int = 7              # profondeur max autorisée après croisement
    mutation_rate: float = 0.9      # µ : probabilité qu'un parent sélectionné mute effectivement
    crossover_rate: float = 0.9     # k : probabilité de croisement d'une paire
    selection: str = "roulette"
    elite_reeval: int = 5           # les 5 meilleurs ...
    reeval_times: int = 5           # ... sont ré-évalués 5 fois (moyenne)
    target_cost: float = 1e-4       # arrêt si θ ≈ 0
    stagnation_generations: int = 8 # arrêt si le meilleur θ ne s'améliore plus
    stagnation_tol: float = 1e-4    # amélioration relative minimale
    seed: int = 42

    @classmethod
    def from_dict(cls, d):
        names = {f.name: f.type for f in fields(cls)}
        out = {}
        for k, v in (d or {}).items():
            if k in names and v not in (None, ""):
                t = cls.__dataclass_fields__[k].type
                out[k] = {"int": int, "float": float, "str": str}.get(t if isinstance(t, str) else t.__name__, str)(v)
        cfg = cls(**out)
        cfg.validate()
        return cfg

    def validate(self):
        if not 8 <= self.pop_size <= 1000:
            raise ValueError("pop_size ∈ [8, 1000]")
        if not 1 <= self.max_generations <= 1000:
            raise ValueError("max_generations ∈ [1, 1000]")
        if not 2 <= self.init_depth <= self.max_depth <= 15:
            raise ValueError("2 ≤ init_depth ≤ max_depth ≤ 15")

    def to_dict(self):
        return asdict(self)
