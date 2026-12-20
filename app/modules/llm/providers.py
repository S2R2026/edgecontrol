"""Fournisseurs de LLM. Chacun implémente complete(cfg, system, user, seed) -> texte.

`cfg` contient : model, base_url, api_key (déchiffrée), temperature, max_tokens, timeout_s.
Les appels réseau utilisent urllib (aucune dépendance).
"""
import hashlib
import json
import random
import urllib.error
import urllib.request

from app.core.registry import Registry

PROVIDERS = Registry("fournisseur LLM")


class LLMError(RuntimeError):
    pass


def _post(url, headers, body, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"content-type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:300]
        raise LLMError(f"HTTP {e.code} : {detail}") from e
    except urllib.error.URLError as e:
        raise LLMError(f"Connexion impossible : {e.reason}") from e


class Provider:
    label = ""
    needs_key = True
    default_base_url = ""
    suggested_models = []
    help = ""

    def complete(self, cfg, system, user, seed=None):
        raise NotImplementedError


@PROVIDERS.register("anthropic")
class Anthropic(Provider):
    label = "Claude (API Anthropic)"
    default_base_url = "https://api.anthropic.com"
    suggested_models = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]
    help = "Clé API depuis la Claude Console. Endpoint POST /v1/messages."

    def complete(self, cfg, system, user, seed=None):
        data = _post(
            (cfg.get("base_url") or self.default_base_url).rstrip("/") + "/v1/messages",
            {"x-api-key": cfg["api_key"] or "", "anthropic-version": "2023-06-01"},
            {"model": cfg["model"], "max_tokens": cfg["max_tokens"], "temperature": cfg["temperature"],
             "system": system, "messages": [{"role": "user", "content": user}]},
            cfg["timeout_s"],
        )
        return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")


@PROVIDERS.register("openai_compatible")
class OpenAICompatible(Provider):
    label = "Compatible OpenAI (OpenAI, Mistral, vLLM, LM Studio…)"
    default_base_url = "https://api.openai.com/v1"
    suggested_models = ["gpt-4o-mini", "mistral-small-latest"]
    help = "Toute API exposant POST {base_url}/chat/completions."

    def complete(self, cfg, system, user, seed=None):
        headers = {"authorization": f"Bearer {cfg['api_key']}"} if cfg.get("api_key") else {}
        body = {"model": cfg["model"], "temperature": cfg["temperature"], "max_tokens": cfg["max_tokens"],
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if seed is not None:
            body["seed"] = seed
        data = _post((cfg.get("base_url") or self.default_base_url).rstrip("/") + "/chat/completions",
                     headers, body, cfg["timeout_s"])
        return data["choices"][0]["message"]["content"]


@PROVIDERS.register("ollama")
class Ollama(Provider):
    label = "Ollama (modèle local)"
    needs_key = False
    default_base_url = "http://localhost:11434"
    suggested_models = ["llama3.1", "qwen2.5", "mistral"]
    help = "Serveur Ollama local : POST {base_url}/api/chat."

    def complete(self, cfg, system, user, seed=None):
        options = {"temperature": cfg["temperature"], "num_predict": cfg["max_tokens"]}
        if seed is not None:
            options["seed"] = seed
        data = _post((cfg.get("base_url") or self.default_base_url).rstrip("/") + "/api/chat", {},
                     {"model": cfg["model"], "stream": False, "options": options,
                      "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
                     cfg["timeout_s"])
        return data["message"]["content"]


# ============================================================================ hors-ligne
@PROVIDERS.register("local_sim")
class LocalSimulator(Provider):
    """LLM simulé, déterministe et hors-ligne.

    Il lit la charge JSON envoyée par les agents / la recherche guidée (clé "task")
    et répond avec une politique experte simple. Il permet de tester toute la chaîne
    sans clé ni réseau, et sert de référence reproductible face aux vrais LLM.
    """
    label = "Simulateur local (hors-ligne, déterministe)"
    needs_key = False
    suggested_models = ["expert-rules-v1"]
    help = "Aucune clé ni réseau : politique experte déterministe. Idéal pour tester."

    def complete(self, cfg, system, user, seed=None):
        try:
            payload = json.loads(user)
        except ValueError:
            return "pong" if "ping" in user.lower() else json.dumps({"reply": "ok"})
        rng = random.Random(seed if seed is not None else int(hashlib.sha256(user.encode()).hexdigest()[:8], 16))
        task = payload.get("task")
        if task == "propose_laws":
            return json.dumps(self._propose(payload, rng))
        if task == "agent_step":
            return json.dumps(self._agent_step(payload))
        return json.dumps({"reply": "pong"})

    # ---- recherche guidée : variantes des meilleures lois
    def _propose(self, p, rng):
        n, laws = int(p.get("n", 5)), []
        best = [b["expr"] for b in p.get("best", [])]
        if not best:
            best = ["2*e + 0.5*ie + 0.2*de"]
        import re
        num = re.compile(r"-?\d+\.?\d*(?:e[-+]?\d+)?")
        for i in range(n):
            src = best[i % len(best)]
            factor = lambda m: f"{float(m.group()) * rng.uniform(0.6, 1.5):.4g}"
            laws.append(num.sub(factor, src))
        if n > 2:
            laws[-1] = f"{rng.uniform(1, 12):.3g}*e + {rng.uniform(0, 4):.3g}*ie + {rng.uniform(0, 3):.3g}*de"
        return {"laws": laws}

    # ---- agent : politique experte par phase
    def _agent_step(self, p):
        allowed = set(p.get("allowed_tools", []))
        done = [h["tool"] for h in p.get("history", [])]
        state = p.get("state", {})
        phase = p.get("phase")
        objective = p.get("objective", "balanced")

        def want(tool):
            return tool in allowed and tool not in done

        if phase == "plan":
            if want("analyze_plant"):
                return {"thought": "Je commence par analyser le comportement du plant en boucle ouverte.",
                        "tool": "analyze_plant", "args": {}}
            an = next((h["result"] for h in p["history"] if h["tool"] == "analyze_plant"), {}) or {}
            if want("list_vms"):
                return {"thought": "Je regarde les CVM disponibles avant de choisir.", "tool": "list_vms", "args": {}}
            if want("choose_vm"):
                return {"thought": "Je prends la CVM la plus rapide : chaque itération sera plus courte, donc moins exposée aux pannes.",
                        "tool": "choose_vm", "args": {"policy": "fastest"}}
            if want("set_objective"):
                eps = {"tracking": 0.001, "energy": 0.1, "robust": 0.02}.get(objective, 0.01)
                return {"thought": f"Objectif « {objective} » : je règle ε = {eps}.",
                        "tool": "set_objective", "args": {"epsilon": eps, "cost_fn": "quadratic"}}
            if want("select_algorithms"):
                unstable, osc = an.get("open_loop_unstable"), an.get("oscillatory")
                algos = [{"name": "pid_de", "params": {"iterations": 30}},
                         {"name": "gp", "params": {"max_generations": 30, "pid_terms": True}}]
                if not unstable and not osc:
                    algos = [{"name": "gp", "params": {"max_generations": 30}},
                             {"name": "pid_pso", "params": {"iterations": 25}}]
                why = "instable ou oscillant : un PID réglé et une GP avec termes intégral/dérivé" if (unstable or osc) \
                    else "stable : la GP peut trouver une forme simple, PSO sert de comparaison"
                return {"thought": f"Le plant est {why}.", "tool": "select_algorithms", "args": {"algorithms": algos}}
            if want("configure_checkpoint"):
                return {"thought": "J'utilise l'intervalle optimal de Young pour le taux de panne courant.",
                        "tool": "configure_checkpoint", "args": {"interval": "optimal"}}
            if want("propose_law"):
                g = an.get("step_gain_estimate") or 1.0
                kp = round(min(max(2.0 / max(abs(g), 0.1), 0.5), 15), 3)
                return {"thought": f"Je propose un PID de départ (gain statique ≈ {g}) comme graine.",
                        "tool": "propose_law", "args": {"expression": f"{kp}*e + {round(kp / 4, 3)}*ie + {round(kp / 8, 3)}*de"}}
            return {"thought": "Le plan est prêt.", "tool": "finish",
                    "args": {"summary": f"Plan : {', '.join(a['name'] for a in state.get('algorithms', []))}, "
                                        f"ε = {state.get('epsilon')}, CVM {state.get('vm', {}).get('policy')}."}}

        if phase == "review":
            if want("get_results"):
                return {"thought": "Je compare les résultats des algorithmes.", "tool": "get_results", "args": {}}
            res = next((h["result"] for h in p["history"] if h["tool"] == "get_results"), {}) or {}
            ranking = res.get("ranking", [])
            best = ranking[0] if ranking else None
            if best and want("request_rerun") and state.get("reruns_left", 0) > 0 and best["cost"] > 0.02:
                it = int(best.get("iterations", 30) * 1.5)
                return {"thought": f"{best['algorithm']} est en tête (θ = {best['cost']:.4g}) mais peut encore progresser : je relance avec plus d'itérations.",
                        "tool": "request_rerun", "args": {"algorithm": best["algorithm"],
                                                          "params": {"iterations": it, "max_generations": it}}}
            return {"thought": "Les résultats sont satisfaisants.", "tool": "finish",
                    "args": {"summary": f"Meilleure loi : {best['algorithm']} (θ = {best['cost']:.4g})." if best
                             else "Aucun résultat."}}
        return {"thought": "Rien à faire.", "tool": "finish", "args": {"summary": "—"}}
