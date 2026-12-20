# GP-01 — Génération et performance nominale des lois

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Vérifier que GP produit, pour chaque graine, une loi exécutable, et situer sa qualité (précision, effort) face au PID de référence et au PID optimisé par évolution différentielle (PID-DE), sur 30 graines.
- **Mesures** : θ, IAE, ISE, dépassement, temps de réponse, erreur finale, énergie ∫σ², |σ| max, chatter ; loi médiane
- **Origine** : article (Tables 3-4), étendu à 30 graines
- **Profil** : complet · durée 43.0 s · 2026-12-19T12:50:24
- **Verdict** : OK

**Résultat clé** : θ GP 0.1191 ± 0.0131 contre PID-DE 0.0779 ± 0.0000 (30 graines)

Moyenne ± IC95 sur 30 graines (les lois de l'article sont uniques : IC = 0).

| Loi | θ | IAE | Dépassement (%) | Temps de réponse (s) | Erreur finale | Énergie ∫σ² | Chatter |
|---|---|---|---|---|---|---|---|
| GP | 0.1191 ± 0.0131 | 1.93 ± 0.28 | 14.73 ± 5.00 | 6.27 ± 1.80 | 0.1170 ± 0.0325 | 31.50 ± 2.53 | 1.52 ± 1.50 |
| PID-DE | 0.0779 ± 0.0000 | 0.67 ± 0.01 | 0.45 ± 0.26 | 5.38 ± 0.19 | 0.0052 ± 0.0006 | 43.88 ± 0.22 | 1.17 ± 0.02 |
| PID article | 0.0792 ± 0.0000 | 0.78 ± 0.00 | 9.39 ± 0.00 | 6.05 ± 0.00 | 0.0061 ± 0.0000 | 43.08 ± 0.00 | 1.17 ± 0.00 |
| PID-DE article | 0.0779 ± 0.0000 | 0.67 ± 0.00 | 0.36 ± 0.00 | 5.30 ± 0.00 | 0.0049 ± 0.0000 | 43.75 ± 0.00 | 1.16 ± 0.00 |
| GP article (21) | 0.0876 ± 0.0000 | 1.17 ± 0.00 | 16.30 ± 0.00 | — | 0.0469 ± 0.0000 | 35.67 ± 0.00 | 0.81 ± 0.00 |

Loi GP médiane : `(tan((α0 + e)) + (exp(e) - (α0 + sin((α0 × α1)))))`

Loi PID-DE médiane : `(((7.3 × e) + (2.74 × ∫e)) + (3.44 × ė))`

## Graphiques

![indicateurs_nominaux.png](indicateurs_nominaux.png)
![reponses_indicielles.png](reponses_indicielles.png)
