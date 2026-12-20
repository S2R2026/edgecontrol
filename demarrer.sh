#!/usr/bin/env sh
# Démarrage d EdgeControl : http://127.0.0.1:5000 (Ctrl+C pour arrêter)
cd "$(dirname "$0")" || exit 1
[ -x .venv/bin/python ] || { echo "Lancez d abord ./installer.sh"; exit 1; }
exec .venv/bin/python run.py
