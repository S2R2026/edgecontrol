"""Rassemble toute la campagne dans un seul fichier de résultats : resultats_tests/RESULTATS_TESTS.xlsx.

- feuille « Synthèse » : un test par ligne (domaine, cas, objectif, profil, durée, verdict, résultat clé) ;
- une feuille par test : tableau(x) agrégé(s) (moyennes ± IC95), puis les données brutes du test.
Sans openpyxl, le fichier produit est resultats_tests/RESULTATS_TESTS.csv (toutes les données brutes,
une colonne « test » en tête).

Appelé automatiquement à la fin de run_all ; peut aussi être lancé seul :
    python -m campaign.consolidate
"""
import csv
import json
import re
import sys

from . import status
from .catalog import CATALOG, DOMAINS
from .common import base_dir, results_dir

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    HAVE_XLSX = True
except ImportError:  # pragma: no cover
    HAVE_XLSX = False

HEAD = PatternFill("solid", fgColor="1F3864")
SUB = PatternFill("solid", fgColor="D9E1F2")
WHITE = Font(color="FFFFFF", bold=True)
BOLD = Font(bold=True)


def _num(v):
    """Convertit une cellule CSV en nombre si possible (pour trier et calculer dans Excel)."""
    if v is None or v == "":
        return None
    if v in ("True", "False"):
        return v == "True"
    try:
        f = float(v)
        return int(f) if f.is_integer() and "." not in v and "e" not in v.lower() else f
    except ValueError:
        return v


def _md_tables(md):
    """Extrait les tableaux Markdown d'un texte : liste de (en-têtes, lignes)."""
    tables, cur = [], []
    for line in (md or "").splitlines() + [""]:
        if line.strip().startswith("|"):
            cur.append(line.strip())
        elif cur:
            rows = [[c.strip().replace("**", "") for c in r.strip("|").split("|")] for r in cur
                    if not re.fullmatch(r"\|?(\s*-+\s*\|)+\s*-*\s*\|?", r)]
            if len(rows) >= 2:
                tables.append((rows[0], rows[1:]))
            cur = []
    return tables


def _rows(test_id):
    p = results_dir(test_id) / "data.csv"
    if not p.exists() or p.stat().st_size == 0:
        return []
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _summary(test_id):
    p = results_dir(test_id) / "summary.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _autosize(ws, max_width=60):
    widths = {}
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None:
                widths[c.column] = max(widths.get(c.column, 0), min(max_width, len(str(c.value)) + 2))
    for col, w in widths.items():
        ws.column_dimensions[get_column_letter(col)].width = max(8, w)


def write_xlsx(path):
    st = status.load()
    wb = Workbook()
    ws = wb.active
    ws.title = "Synthèse"
    ws.append([f"Plan de tests EdgeControl — {len(CATALOG)} tests — généré le {status.now()}"])
    ws["A1"].font = Font(bold=True, size=13)
    ws.append([])
    head = ["Test", "Axe", "Cas", "Titre", "But", "Mesures", "Protocole", "Question", "Hypothèses", "Limites",
            "Critère", "État", "Profil", "Terminé le", "Durée (s)", "Verdict", "Résultat clé", "Feuille"]
    ws.append(head)
    for c in ws[3]:
        c.fill, c.font = HEAD, WHITE
    for spec in CATALOG:
        t = st["tests"].get(spec.id, {})
        ws.append([spec.id, DOMAINS[spec.domain], spec.case, spec.title, spec.objective, spec.measures, spec.origin,
                   spec.question, ", ".join(spec.hypotheses), ", ".join(spec.limits), spec.criterion,
                   t.get("state"), t.get("profile"), t.get("finished"), t.get("duration_s"), t.get("verdict"),
                   t.get("headline") or t.get("error"), spec.id])
        ws.cell(ws.max_row, 18).hyperlink = f"#'{spec.id}'!A1"
        ws.cell(ws.max_row, 18).font = Font(color="0563C1", underline="single")
    _autosize(ws)
    for col in ("E", "F", "G", "K", "Q"):
        ws.column_dimensions[col].width = 60
        for c in ws[col][3:]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B4"

    for spec in CATALOG:
        s = _summary(spec.id)
        sh = wb.create_sheet(spec.id)
        sh.append([f"{spec.id} — {spec.title}"])
        sh["A1"].font = Font(bold=True, size=13)
        sh.append([f"But : {spec.objective}"])
        sh.append([f"Résultat clé : {s.get('headline', '—')}"])
        sh.append([f"Profil : {s.get('profile', '—')} · verdict : {s.get('verdict', '—')} · terminé le {s.get('finished', '—')}"])
        sh.append(["← Synthèse"])
        sh.cell(sh.max_row, 1).hyperlink = "#'Synthèse'!A1"
        sh.cell(sh.max_row, 1).font = Font(color="0563C1", underline="single")
        for k, (hdr, body) in enumerate(_md_tables(s.get("markdown", "")), 1):
            sh.append([])
            sh.append([f"Résultats agrégés ({k}) : moyenne ± demi-largeur de l'IC à 95 %"])
            sh.cell(sh.max_row, 1).font = BOLD
            sh.append(hdr)
            for c in sh[sh.max_row]:
                c.fill, c.font = SUB, BOLD
            for r in body:
                sh.append(r)
        rows = _rows(spec.id)
        if rows:
            sh.append([])
            sh.append([f"Données brutes ({len(rows)} lignes) : results/{spec.id}/data.csv"])
            sh.cell(sh.max_row, 1).font = BOLD
            keys = list(rows[0])
            sh.append(keys)
            for c in sh[sh.max_row]:
                c.fill, c.font = SUB, BOLD
            for r in rows:
                sh.append([_num(r.get(k)) for k in keys])
        _autosize(sh, 40)
        sh.column_dimensions["A"].width = max(sh.column_dimensions["A"].width or 0, 22)
    wb.save(path)
    return path


def write_csv(path):
    keys, all_rows = ["test"], []
    for spec in CATALOG:
        for r in _rows(spec.id):
            keys += [k for k in r if k not in keys]
            all_rows.append({"test": spec.id, **r})
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(all_rows)
    return path


def consolidate():
    if HAVE_XLSX:
        return write_xlsx(base_dir() / "RESULTATS_TESTS.xlsx")
    return write_csv(base_dir() / "RESULTATS_TESTS.csv")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    print(f"Fichier de résultats : {consolidate()}")
