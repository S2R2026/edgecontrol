# B-03 — Fiabilité : dispersion entre exécutions et pire cas

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Mesurer la limite L3 : dispersion de θ entre graines, pire run, probabilité d'obtenir une loi de bonne qualité, à partir des runs de B-01.
- **Mesures** : écart-type, écart interquartile, 90ᵉ centile et pire θ, P(θ ≤ θ*), taux d'arrêt par stagnation
- **Origine** : réanalyse de B-01
- **Profil** : complet · durée 0.0 s · 2026-12-19T13:09:22
- **Verdict** : OK

**Résultat clé** : dispersion plus faible que GP (écart interquartile et 90ᵉ centile) : GP-M, GP-C, GP-MC, GP-CR, GP-MCR

Réanalyse des runs de B-01. θ* = 0.1079. Une variante est plus fiable si son écart interquartile et son 90ᵉ centile sont tous deux plus bas que ceux de GP.

| Configuration | θ médian | Écart-type | Écart interquartile | 90ᵉ centile | Pire θ | P(θ ≤ θ*) | Arrêts par stagnation |
|---|---|---|---|---|---|---|---|
| GP | 0.1079 | 0.0366 | 0.0237 | 0.1551 | 0.2195 | 50 % | 0 % |
| GP-M | 0.0976 | 0.0285 | 0.0207 | 0.1421 | 0.2195 | 70 % | 0 % |
| GP-R | 0.1087 | 0.0359 | 0.0338 | 0.1675 | 0.2295 | 50 % | 0 % |
| GP-C | 0.0932 | 0.0057 | 0.0094 | 0.0981 | 0.0981 | 100 % | 0 % |
| GP-MR | 0.1174 | 0.0485 | 0.0789 | 0.2131 | 0.2289 | 40 % | 0 % |
| GP-MC | 0.0900 | 0.0028 | 0.0026 | 0.0904 | 0.0935 | 100 % | 0 % |
| GP-CR | 0.0900 | 0.0046 | 0.0060 | 0.0955 | 0.0981 | 100 % | 0 % |
| GP-MCR | 0.0899 | 0.0045 | 0.0026 | 0.0925 | 0.0973 | 100 % | 0 % |

## Graphiques

![graphique.png](graphique.png)
