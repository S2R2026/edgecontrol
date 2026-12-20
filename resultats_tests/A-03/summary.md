# A-03 — Constitution de la base de cas (SVM)

- **Domaine / cas** : Référence : GP de l'article / référence
- **But** : Construire la base de cas utilisée par C : plants historiques du même type (m, k, c tirés à ×/÷ 1,5 du nominal), une loi GP standard et les 10 meilleures lois de la population finale par plant, stockées en JSON comme dans une SVM.
- **Mesures** : nombre de cas, θ de chaque cas, distance au procédé nominal, taille (Ko)
- **Origine** : 20 plants historiques (graine 2024), GP standard graine 43
- **Profil** : complet · durée 15.0 s · 2026-12-12T12:42:02
- **Verdict** : OK

**Résultat clé** : 20 cas stockés (41 Ko) ; distance au procédé nominal de 0.114 à 0.325

Plants historiques masse-ressort : m, k, c tirés log-uniformément à ×/÷ 1,5 du nominal (graine 2024), hors d'un voisinage de 5 % du procédé nominal. Pour chacun : GP standard (graine 43), meilleure loi et 10 meilleures lois de la population finale. Distance = moyenne quadratique des log-rapports des paramètres.

| Cas | m | k | c | θ | Distance au nominal |
|---|---|---|---|---|---|
| H01 | 0.976 | 2.4067 | 0.2559 | 0.2283 | 0.142 |
| H02 | 1.369 | 1.8594 | 0.3576 | 0.1362 | 0.212 |
| H03 | 0.8266 | 1.6266 | 0.3866 | 0.1025 | 0.219 |
| H04 | 0.9986 | 1.8681 | 0.3609 | 0.0953 | 0.114 |
| H05 | 1.456 | 1.7138 | 0.354 | 0.2254 | 0.253 |
| H06 | 1.0158 | 2.4127 | 0.4499 | 0.1080 | 0.258 |
| H07 | 0.7881 | 2.4546 | 0.2924 | 0.1353 | 0.182 |
| H08 | 1.1847 | 2.704 | 0.2256 | 0.1176 | 0.259 |
| H09 | 0.7921 | 1.8621 | 0.2097 | 0.0914 | 0.250 |
| H10 | 0.8851 | 1.8692 | 0.2212 | 0.2168 | 0.193 |
| H11 | 1.2183 | 2.4751 | 0.2745 | 0.1179 | 0.175 |
| H12 | 0.8821 | 1.5696 | 0.2827 | 0.1024 | 0.161 |
| H13 | 0.8617 | 1.5861 | 0.4043 | 0.1480 | 0.234 |
| H14 | 0.8028 | 1.3778 | 0.2401 | 0.0839 | 0.281 |
| H15 | 0.6772 | 2.6898 | 0.3965 | 0.1192 | 0.325 |
| H16 | 0.8636 | 2.9051 | 0.384 | 0.1275 | 0.272 |
| H17 | 0.938 | 1.4601 | 0.3989 | 0.1841 | 0.248 |
| H18 | 1.0904 | 1.6075 | 0.4482 | 0.1137 | 0.269 |
| H19 | 0.8968 | 1.572 | 0.2984 | 0.1069 | 0.153 |
| H20 | 1.3138 | 1.4953 | 0.2738 | 0.1226 | 0.236 |

## Graphiques

![graphique.png](graphique.png)
