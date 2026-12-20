# GP-09 — Généralité sur d'autres procédés

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Vérifier que les constats faits sur le bras robotisé valent pour d'autres procédés : moteur à courant continu, procédé instable, réservoir non linéaire (GP contre PID-DE).
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie, chatter sous bruit 0,05, divergences
- **Origine** : nouveau
- **Profil** : complet · durée 67.0 s · 2026-12-12T07:29:26
- **Verdict** : OK

**Résultat clé** : Moteur à courant continu : θ GP 0.027 ± 0.001 / PID-DE 0.017 ± 0.001 ; Procédé instable (a = 0,8) : θ GP 0.009 ± 0.001 / PID-DE 0.009 ± 0.000 ; Réservoir (non linéaire) : θ GP 0.018 ± 0.002 / PID-DE 0.011 ± 0.000

Moyenne ± IC95 sur 30 graines par méthode et par procédé (référence 1, 10 s, pas 0,05 s, coût quadratique ℧ = 0,01).

| Procédé | Méthode | θ | IAE | Dépassement (%) | Erreur finale | Énergie | Chatter (bruit 0.05) | Divergences |
|---|---|---|---|---|---|---|---|---|
| Moteur à courant continu | GP | 0.0274 ± 0.0010 | 0.62 ± 0.07 | 25.41 ± 4.98 | 0.0272 ± 0.0074 | 4.87 ± 0.09 | 1.42 ± 0.41 | 0 |
| Moteur à courant continu | PID-DE | 0.0172 ± 0.0009 | 0.18 ± 0.03 | 10.94 ± 2.64 | 0.0000 ± 0.0000 | 6.26 ± 0.10 | 18.34 ± 0.93 | 0 |
| Procédé instable (a = 0,8) | GP | 0.0092 ± 0.0005 | 0.27 ± 0.05 | 0.86 ± 0.63 | 0.0216 ± 0.0042 | 6.79 ± 0.36 | 25.42 ± 10.32 | 0 |
| Procédé instable (a = 0,8) | PID-DE | 0.0092 ± 0.0000 | 0.14 ± 0.00 | 11.02 ± 0.05 | 0.0000 ± 0.0000 | 8.03 ± 0.01 | 29.21 ± 1.05 | 0 |
| Réservoir (non linéaire) | GP | 0.0178 ± 0.0018 | 0.62 ± 0.12 | 0.89 ± 0.72 | 0.0475 ± 0.0131 | 6.48 ± 0.71 | 13.16 ± 8.82 | 0 |
| Réservoir (non linéaire) | PID-DE | 0.0108 ± 0.0000 | 0.08 ± 0.00 | 0.07 ± 0.13 | 0.0000 ± 0.0000 | 7.85 ± 0.02 | 11.40 ± 0.07 | 0 |

## Graphiques

![autres_procedes.png](autres_procedes.png)
