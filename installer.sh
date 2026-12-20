#!/usr/bin/env sh
# Installation d EdgeControl : environnement Python local et dépendances (à faire une seule fois)
cd "$(dirname "$0")" || exit 1
command -v python3 >/dev/null || { echo "Python 3.10 ou plus récent est requis"; exit 1; }
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip --version >/dev/null 2>&1 || .venv/bin/python -m ensurepip --upgrade --default-pip || { echo "pip absent : installez le paquet python3-venv / python3-pip puis supprimez .venv"; exit 1; }
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
echo "Installation terminée. Lancez ./demarrer.sh"
