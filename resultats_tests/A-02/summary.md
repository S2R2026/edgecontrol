# A-02 — Non-régression du GP standard

- **Domaine / cas** : Référence : GP de l'article / validation
- **But** : Vérifier que l'ajout des variantes ne modifie pas GP : la fabrique make_engine('standard') et le moteur hybride sans enrichissement donnent, graine par graine, exactement la même loi et le même θ que le GPEngine d'origine.
- **Mesures** : loi et θ identiques (verdict par graine)
- **Origine** : mêmes graines que A-01 ; trois chemins de code comparés
- **Profil** : complet · durée 57.3 s · 2026-12-12T12:41:47
- **Verdict** : OK

**Résultat clé** : GP standard inchangé : fabrique 30/30, moteur hybride sans enrichissement 30/30 graines identiques

Trois chemins de code exécutés avec la même graine : GPEngine (article), make_engine('standard') et HybridGPEngine sans M, R ni C. Identique = même loi, même θ, même nombre d'évaluations.

| Graine | θ GPEngine | θ fabrique | θ hybride sans enrichissement | Identiques |
|---|---|---|---|---|
| 43 | 0.111075 | 0.111075 | 0.111075 | oui |
| 44 | 0.104355 | 0.104355 | 0.104355 | oui |
| 45 | 0.098888 | 0.098888 | 0.098888 | oui |
| 46 | 0.096941 | 0.096941 | 0.096941 | oui |
| 47 | 0.092956 | 0.092956 | 0.092956 | oui |
| 48 | 0.126047 | 0.126047 | 0.126047 | oui |
| 49 | 0.119535 | 0.119535 | 0.119535 | oui |
| 50 | 0.099339 | 0.099339 | 0.099339 | oui |
| 51 | 0.094418 | 0.094418 | 0.094418 | oui |
| 52 | 0.090346 | 0.090346 | 0.090346 | oui |
| 53 | 0.109641 | 0.109641 | 0.109641 | oui |
| 54 | 0.102570 | 0.102570 | 0.102570 | oui |
| 55 | 0.097853 | 0.097853 | 0.097853 | oui |
| 56 | 0.095780 | 0.095780 | 0.095780 | oui |
| 57 | 0.219524 | 0.219524 | 0.219524 | oui |
| 58 | 0.095236 | 0.095236 | 0.095236 | oui |
| 59 | 0.218676 | 0.218676 | 0.218676 | oui |
| 60 | 0.106181 | 0.106181 | 0.106181 | oui |
| 61 | 0.112019 | 0.112019 | 0.112019 | oui |
| 62 | 0.213111 | 0.213111 | 0.213111 | oui |
| 63 | 0.096975 | 0.096975 | 0.096975 | oui |
| 64 | 0.155064 | 0.155064 | 0.155064 | oui |
| 65 | 0.113622 | 0.113622 | 0.113622 | oui |
| 66 | 0.124542 | 0.124542 | 0.124542 | oui |
| 67 | 0.116730 | 0.116730 | 0.116730 | oui |
| 68 | 0.086889 | 0.086889 | 0.086889 | oui |
| 69 | 0.141157 | 0.141157 | 0.141157 | oui |
| 70 | 0.119939 | 0.119939 | 0.119939 | oui |
| 71 | 0.093141 | 0.093141 | 0.093141 | oui |
| 72 | 0.120638 | 0.120638 | 0.120638 | oui |

