# GC-02 — GP checkpointé sans panne

- **Domaine / cas** : Article — GP + checkpointing / normal
- **But** : Chiffrer le surcoût des sauvegardes sur GP quand rien ne tombe et vérifier que la loi produite est identique à celle obtenue sans checkpoint.
- **Mesures** : temps CVM, checkpoints, surcoût (%), loi identique
- **Origine** : nouveau
- **Profil** : complet · durée 74.1 s · 2026-12-12T07:34:14
- **Verdict** : RÉUSSI

**Résultat clé** : sans panne, une sauvegarde par génération coûte 79.7 ± 0.9 % ; loi identique : oui

| Stratégie | Temps CVM ± IC95 (s) | Checkpoints | Surcoût (%) | Loi identique |
|---|---|---|---|---|
| aucun | 12.08 ± 2.33 | 0.0 ± 0.0 | 0.0 ± 0.0 | 30/30 |
| une sauvegarde par génération | 21.85 ± 4.31 | 19.5 ± 4.0 | 79.7 ± 0.9 | 30/30 |
| toutes les 5 s | 12.96 ± 2.57 | 1.8 ± 0.5 | 6.6 ± 0.9 | 30/30 |

## Graphiques

![surcout_sans_panne.png](surcout_sans_panne.png)
