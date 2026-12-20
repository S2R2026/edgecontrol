# GP-03 — Variantes de GP

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Mesurer l'effet de la configuration de GP (sélection par roulette ou tournoi, feuilles ∫e et de/dt) pour savoir si les limites observées viennent de GP ou de sa configuration.
- **Mesures** : θ, erreur finale, IAE, énergie
- **Origine** : nouveau
- **Profil** : complet · durée 75.7 s · 2026-12-12T07:27:02
- **Verdict** : OK

**Résultat clé** : meilleure variante : tournoi + ∫e, de/dt (θ 0.1001 ± 0.0071, erreur finale 0.0809 ± 0.0315)

| Variante | theta | steady_error | iae | energy |
|---|---|---|---|---|
| roulette | 0.1191 ± 0.0131 | 0.1170 ± 0.0325 | 1.9349 ± 0.2798 | 31.5027 ± 2.5333 |
| tournoi | 0.1094 ± 0.0093 | 0.1216 ± 0.0342 | 1.7698 ± 0.2572 | 31.9452 ± 2.4942 |
| roulette + ∫e, de/dt | 0.1186 ± 0.0113 | 0.1037 ± 0.0354 | 1.8229 ± 0.2794 | 33.1313 ± 2.9767 |
| tournoi + ∫e, de/dt | 0.1001 ± 0.0071 | 0.0809 ± 0.0315 | 1.4675 ± 0.2262 | 34.1576 ± 2.3624 |

## Graphiques

![variantes.png](variantes.png)
