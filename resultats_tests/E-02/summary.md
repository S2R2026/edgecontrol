# E-02 — Taille et coût de l'état sauvegardé

- **Domaine / cas** : Compatibilité avec le checkpointing / mesure
- **But** : Mesurer ce que chaque variante ajoute à l'état GP sauvegardé en SVM (table Q du bandit, journal des actions) et les temps réels de sérialisation, sauvegarde et restauration.
- **Mesures** : taille (Ko), sérialisation, sauvegarde, restauration (ms), durée simulée d'une génération
- **Origine** : 8 configurations ; état après 1, 10 et 50 générations
- **Profil** : complet · durée 22.8 s · 2026-12-19T14:11:24
- **Verdict** : OK

**Résultat clé** : état GP 16 Ko ; ajout des variantes au plus 0.8 Ko (GP-MCR) ; restauration ≤ 16 ms

État sérialisé en JSON comme en SVM, écrit sur disque (fsync) puis relu et restauré dans un moteur neuf ; mesures sur cette machine. Écart = taille totale par rapport à GP (la population diffère d'une variante à l'autre) ; « part variante » = ce que la variante ajoute à l'état.

| Configuration | Génération | État (Ko) | Part variante (Ko) | Écart vs GP | Sérialisation (ms) | Sauvegarde (ms) | Restauration (ms) | Génération simulée (s) |
|---|---|---|---|---|---|---|---|---|
| GP | 10 | 16.3 | 0.00 | +0.0 % | 1.4 | 14.9 | 12.3 | 0.56 |
| GP-M | 43 | 25.6 | 0.75 | +57.4 % | 2.1 | 14.9 | 11.9 | 0.56 |
| GP-R | 9 | 14.3 | 0.32 | -12.0 % | 1.1 | 21.9 | 11.6 | 0.56 |
| GP-C | 8 | 17.3 | 0.29 | +6.2 % | 1.5 | 13.5 | 13.7 | 0.56 |
| GP-MR | 24 | 18.8 | 0.61 | +15.4 % | 1.4 | 20.1 | 11.6 | 0.56 |
| GP-MC | 7 | 17.6 | 0.32 | +8.2 % | 1.5 | 17.7 | 16.1 | 0.56 |
| GP-CR | 8 | 17.7 | 0.30 | +8.6 % | 2.0 | 18.1 | 15.0 | 0.56 |
| GP-MCR | 34 | 23.1 | 0.76 | +42.0 % | 1.7 | 17.9 | 15.2 | 1.50 |

## Graphiques

![graphique.png](graphique.png)
