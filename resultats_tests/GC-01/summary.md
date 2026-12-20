# GC-01 — Coût réel de sauvegarde et de restauration de l'état GP

- **Domaine / cas** : Article — GP + checkpointing / mesure
- **But** : Remplacer le φc supposé (0,5 s) par une mesure : taille de l'état GP et temps réels de sauvegarde, de transfert et de restauration sur la machine.
- **Mesures** : taille (Ko), sauvegarde, restauration, transfert (ms), durée d'une génération
- **Origine** : nouveau
- **Profil** : complet · durée 36.3 s · 2026-12-12T07:32:58
- **Verdict** : OK

**Résultat clé** : population 40 : état de 13.7 Ko, sauvegarde 9.69 ms + transfert 100 Mbit/s 1.12 ms → φc réaliste ≈ 10.8 ms (0,5 s dans l'article)

Machine : Windows 11, Python 3.14.7, 12 cœurs. Médiane de 20 sauvegardes par mesure, 3 graines par population ; temps réels, donc propres à cette machine.

| Population | Taille (Ko) | gzip (Ko) | Sauvegarde (ms) | Restauration (ms) | Une génération (ms) | Transfert 100 Mbit/s (ms) | Transfert 1 Gbit/s (ms) |
|---|---|---|---|---|---|---|---|
| 20 | 10.3 ± 0.6 | 4.3 ± 0.1 | 10.90 ± 3.00 | 2.53 ± 0.96 | 78.3 ± 28.3 | 0.84 ± 0.05 | 0.08 ± 0.01 |
| 40 | 13.7 ± 1.4 | 4.7 ± 0.1 | 9.69 ± 1.39 | 2.60 ± 0.31 | 127.6 ± 45.7 | 1.12 ± 0.11 | 0.11 ± 0.01 |
| 100 | 21.1 ± 0.7 | 5.7 ± 0.1 | 11.11 ± 0.56 | 3.60 ± 0.26 | 243.5 ± 97.4 | 1.73 ± 0.06 | 0.17 ± 0.01 |
| 200 | 36.1 ± 0.4 | 7.6 ± 0.0 | 14.82 ± 3.37 | 6.22 ± 0.65 | 320.6 ± 145.3 | 2.95 ± 0.03 | 0.30 ± 0.00 |
| 400 | 65.3 ± 0.9 | 11.0 ± 0.2 | 19.70 ± 1.22 | 10.32 ± 0.93 | 680.6 ± 219.9 | 5.35 ± 0.07 | 0.54 ± 0.01 |

φc réaliste (population 40, disque local + transfert à 100 Mbit/s) : **10.8 ms**.

## Graphiques

![cout_reel_sauvegarde.png](cout_reel_sauvegarde.png)
