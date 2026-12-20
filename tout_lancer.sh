#!/usr/bin/env bash
# EdgeControl - TOUT LANCER (Linux / macOS) : plan complet des 68 tests, reprise automatique si interrompu.
cd "$(dirname "$0")"
export PYTHONUTF8=1
if [ ! -x .venv/bin/python ]; then
  echo "[1/3] Installation de l'environnement Python..."
  python3 -m venv .venv && .venv/bin/python -m pip install --upgrade pip || exit 1
fi
.venv/bin/python -c "import flask, cryptography, matplotlib, openpyxl" 2>/dev/null || .venv/bin/python -m pip install -r requirements.txt || exit 1
echo "[2/3] Lancement des 68 tests (profil complet, environ 6 à 8 h) — début : $(date)"
.venv/bin/python -m campaign.lancer
code=$?
echo "[3/3] Terminé : $(date) — résultats : $(pwd)/resultats_tests"
exit $code
