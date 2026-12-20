# GC-09 — Checkpoint contre redondance

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Comparer le checkpoint aux solutions classiques (CVM de secours à chaud, réplication active) en temps et en ressources consommées, faute de travail publié comparable.
- **Mesures** : temps CVM, gain, CVM·s consommées, évaluations recalculées
- **Origine** : nouveau
- **Profil** : complet · durée 1096.0 s · 2026-12-12T12:32:15
- **Verdict** : OK

**Résultat clé** : temps : Young 24.8 ± 11.6 %, secours à chaud 40.4 ± 12.7 %, réplication 30.8 ± 11.4 % ; CVM·s : Young 15.9 contre 25.3 (secours) et 29.3 (réplication)

Secours à chaud : synchronisation de l'état à chaque génération (10 ms), bascule en 0.5 s. Réplication active : deux CVM indépendantes, la première qui termine l'emporte. CVM·s = temps × nombre de CVM mobilisées.

| Stratégie | Ressources | Temps ± IC95 (s) | Gain en temps | CVM·s consommées | Éval. recalculées | Loi identique |
|---|---|---|---|---|---|---|
| aucun | 1 CVM | 21.20 ± 3.16 | — | 21.20 ± 3.16 | 559 ± 175 | 300/300 |
| young | 1 CVM + stockage SVM | 15.94 ± 1.19 | 24.8 ± 11.6 % | 15.94 ± 1.19 | 152 ± 35 | 300/300 |
| secours à chaud | 2 CVM | 12.63 ± 0.77 | 40.4 ± 12.7 % | 25.27 ± 1.55 | 1 ± 1 | 300/300 |
| réplication active | 2 CVM | 14.67 ± 1.54 | 30.8 ± 11.4 % | 29.33 ± 3.07 | 161 ± 74 | 300/300 |

## Graphiques

![checkpoint_contre_redondance.png](checkpoint_contre_redondance.png)
