"""Lanceur exécuté dans le sous-processus : importe le script et appelle propose(request).

Usage : python -I sandbox_runner.py plugin.py < request.json > response.json
Ce fichier ne dépend d'aucun module de l'application.
"""
import importlib.util
import json
import sys


def main():
    request = json.loads(sys.stdin.read())
    spec = importlib.util.spec_from_file_location("user_plugin", sys.argv[1])
    plugin = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(plugin)
    if not hasattr(plugin, "propose"):
        raise SystemExit("Le script doit définir une fonction propose(request) -> dict")
    response = plugin.propose(request)
    sys.stdout.write(json.dumps(response))


if __name__ == "__main__":
    main()
