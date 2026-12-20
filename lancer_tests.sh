#!/usr/bin/env bash
# EdgeControl - tests de performance : équivalent Linux / macOS de lancer_tests.bat (mêmes arguments).
cd "$(dirname "$0")"
export PYTHONUTF8=1
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv && .venv/bin/python -m pip install --upgrade pip && .venv/bin/python -m pip install -r requirements.txt
fi
.venv/bin/python -c "import matplotlib, openpyxl" 2>/dev/null || .venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m campaign.lancer "$@"
echo "Résultats : $(pwd)/resultats_tests"
