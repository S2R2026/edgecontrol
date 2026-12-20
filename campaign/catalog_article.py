"""Partie I de la campagne : les 41 tests de la campagne de l'article (quatre axes), conservés sans modification.

  GP : génération des lois de commande par GP (comparées aux PID), sans panne puis panne en exploitation ;
  CK : checkpointing d'une tâche de calcul générique (60 000 MI sur 2 000 MIPS, section 5.4 de l'article) ;
  GC : GP exécuté sous l'exécuteur checkpointé (le couple GP + checkpointing proposé) ;
  AR : tests de l'article rejoués avec leur protocole d'origine (Tables 3 à 11).

Cas : « normal » = sans panne ; « pannes » = pannes de CVM pendant le calcul ou la sauvegarde,
restaurations réussies ou échouées ; « validation » = exactitude du modèle ou de la reprise ;
« mesure » = mesure réelle sur la machine ; « analyse » = analyse de rentabilité ;
« réplication » = comparaison valeur par valeur avec l'article.

Chaque test porte son but (objective), les grandeurs mesurées, son origine et, s'il existait déjà dans
la campagne précédente, son ancien identifiant (previous).
"""
import importlib
from dataclasses import dataclass, field


@dataclass
class TestSpec:
    id: str
    domain: str          # GP, CK, GC, AR
    case: str            # normal, pannes, validation, mesure, analyse, réplication
    title: str
    objective: str       # but du test
    measures: str
    origin: str
    runner: str          # "module:fonction"
    depends: list = field(default_factory=list)
    previous: str = ""   # identifiant dans la campagne précédente

    def run(self, profile, jobs):
        mod, fn = self.runner.split(":")
        return getattr(importlib.import_module(f"campaign.{mod}"), fn)(self, profile, jobs)


T = TestSpec
CATALOG = [
    # ===================================================================== GP : génération des lois
    T("GP-01", "GP", "normal", "Génération et performance nominale des lois",
      "Vérifier que GP produit, pour chaque graine, une loi exécutable, et situer sa qualité (précision, "
      "effort) face au PID de référence et au PID optimisé par évolution différentielle (PID-DE), sur 30 graines.",
      "θ, IAE, ISE, dépassement, temps de réponse, erreur finale, énergie ∫σ², |σ| max, chatter ; loi médiane",
      "article (Tables 3-4), étendu à 30 graines", "tests_gp:gp_n1", previous="GP-N1"),
    T("GP-02", "GP", "normal", "Convergence et budget de recherche",
      "Comprendre la dispersion des lois GP : courbe de convergence de θ par génération, nombre de "
      "générations réellement effectuées et raison d'arrêt (stagnation, cible, budget).",
      "θ(génération) moyen ± IC95, générations effectuées, raisons d'arrêt",
      "nouveau", "tests_gp:gp_n2", ["GP-01"], "GP-N2"),
    T("GP-03", "GP", "normal", "Variantes de GP",
      "Mesurer l'effet de la configuration de GP (sélection par roulette ou tournoi, feuilles ∫e et de/dt) "
      "pour savoir si les limites observées viennent de GP ou de sa configuration.",
      "θ, erreur finale, IAE, énergie", "nouveau", "tests_gp:gp_n5", previous="GP-N5"),
    T("GP-04", "GP", "normal", "Robustesse au bruit de mesure",
      "Mesurer la sensibilité de chaque loi à un bruit de mesure croissant, en particulier l'agitation de la "
      "commande (usure des actionneurs), argument principal en faveur de GP.",
      "IAE, énergie, chatter, erreur finale pour un bruit de 0 ; 0,02 ; 0,05 ; 0,1",
      "article (Table 6), étendu", "tests_gp:gp_n3", ["GP-01"], "GP-N3"),
    T("GP-05", "GP", "normal", "Rejet de perturbation",
      "Mesurer la capacité de chaque loi à revenir à la consigne après un choc sur la position en régime "
      "établi (point faible attendu d'une loi sans action intégrale).",
      "temps de retour dans la bande des 5 %, écart maximal, IAE après le choc (chocs 0,2 ; 0,5 ; 1)",
      "article (Table 5), étendu", "tests_gp:gp_n4", ["GP-01"], "GP-N4"),
    T("GP-06", "GP", "normal", "Comparaison équitable GP / PID",
      "Rendre la comparaison défendable : saturer les PID dans la plage de la loi GP, filtrer leur dérivée, "
      "et initialiser GP avec la loi PID-DE pour voir si GP peut l'améliorer.",
      "θ, IAE, dépassement, erreur finale, énergie ; chatter et énergie sous bruit 0,1",
      "nouveau", "tests_realisme:gp_n6", ["GP-01"], "GP-N6"),
    T("GP-07", "GP", "normal", "Sensibilité aux variations du procédé",
      "Mesurer la dégradation d'une loi apprise sur le procédé nominal quand le procédé change (masse, raideur, "
      "amortissement), pour justifier la ré-optimisation de la loi par GP (testée en GC-11).",
      "θ, IAE, erreur finale, divergences selon m, k et c",
      "nouveau", "tests_complements:gp_variations", ["GP-01"]),
    T("GP-08", "GP", "normal", "Effet du retard réseau de l'edge",
      "Mesurer la tolérance de chaque loi au retard aller-retour entre le plant et le serveur edge "
      "(0 à 400 ms), qui s'ajoute à la boucle de commande à distance.",
      "θ, IAE, dépassement, chatter, divergences selon le retard",
      "nouveau", "tests_complements:gp_delay", ["GP-01"]),
    T("GP-09", "GP", "normal", "Généralité sur d'autres procédés",
      "Vérifier que les constats faits sur le bras robotisé valent pour d'autres procédés : moteur à courant "
      "continu, procédé instable, réservoir non linéaire (GP contre PID-DE).",
      "θ, IAE, dépassement, erreur finale, énergie, chatter sous bruit 0,05, divergences",
      "nouveau", "tests_complements:gp_n7", previous="GP-N7"),
    T("GP-10", "GP", "pannes", "Panne de CVM pendant l'exploitation de la loi",
      "Mesurer ce que devient le plant quand la CVM qui applique la loi tombe (le checkpoint protège le calcul, "
      "pas la commande) : transitoire ou régime établi, actionneur qui maintient σ ou passe à σ = 0.",
      "dérive pendant la panne, temps de récupération, IAE après la panne, divergences",
      "nouveau", "tests_gp:gp_f1", ["GP-01"], "GP-F1"),
    # ===================================================================== CK : checkpointing générique
    T("CK-01", "CK", "normal", "Coût du checkpointing sans panne",
      "Chiffrer le prix des sauvegardes quand aucune panne ne survient, selon l'intervalle et le coût de "
      "sauvegarde φc.", "temps total, nombre de checkpoints, surcoût (%)", "nouveau",
      "tests_checkpoint:ck_n1", previous="CK-N1"),
    T("CK-02", "CK", "pannes", "Configuration de référence et intervalle optimal",
      "Établir le gain du checkpoint dans la configuration de l'article (Young, φ/K*, sans checkpoint) et "
      "vérifier que l'intervalle de Young est proche de l'optimum simulé.",
      "temps moyen ± IC95, gain apparié, travail perdu, sauvegardes, reprises ; balayage de l'intervalle",
      "article (Table 7, Fig. 14)", "tests_checkpoint:ck_f1", previous="CK-F1"),
    T("CK-03", "CK", "pannes", "Sensibilité au taux de panne η",
      "Situer à partir de quelle fréquence de pannes le checkpoint devient utile (η de 0 à 0,2 s⁻¹).",
      "temps moyen, gain, H(K*)", "article (Table 8), étendu", "tests_checkpoint:ck_f2", previous="CK-F2"),
    T("CK-04", "CK", "pannes", "Sensibilité au coût de sauvegarde φc",
      "Trouver le coût de sauvegarde au-delà duquel le checkpoint est perdant et vérifier que le modèle, avec "
      "l'option « sans checkpoint », le détecte.", "temps moyen, gain, stratégie conseillée par le modèle",
      "article (Tables 9 et 11)", "tests_checkpoint:ck_f3", previous="CK-F3"),
    T("CK-05", "CK", "pannes", "Restaurations échouées (p)",
      "Mesurer l'effet d'un checkpoint corrompu ou d'une SVM indisponible : à partir de quelle fiabilité de "
      "restauration le checkpoint est rentable.", "temps moyen, restaurations échouées, redémarrages, écart au modèle",
      "article (Table 10), étendu", "tests_checkpoint:ck_f4", previous="CK-F4"),
    T("CK-06", "CK", "pannes", "Coûts de reprise ε et δ",
      "Vérifier que le gain ne dépend pas d'un choix arbitraire des durées de rollback ε et de redémarrage δ.",
      "temps moyen avec et sans checkpoint, gain", "nouveau", "tests_checkpoint:ck_f5", previous="CK-F5"),
    T("CK-07", "CK", "pannes", "Pannes pendant la sauvegarde",
      "Mesurer la part des sauvegardes perdues quand la CVM tombe pendant l'écriture du checkpoint.",
      "sauvegardes interrompues par run, part des sauvegardes perdues, temps moyen", "nouveau",
      "tests_checkpoint:ck_f6", previous="CK-F6"),
    T("CK-08", "CK", "pannes", "Pannes non exponentielles (Weibull)",
      "Vérifier que le checkpoint reste rentable quand les pannes ne suivent pas la loi exponentielle supposée "
      "par Young (pannes groupées ou d'usure, même MTBF).", "temps moyen et gain pour une forme k de 0,5 à 3",
      "nouveau", "tests_realisme:ck_f7", previous="CK-F7"),
    T("CK-09", "CK", "validation", "Granularité de la tâche",
      "Vérifier que le découpage de la tâche en unités (seuls instants où l'on peut sauvegarder) ne fausse pas "
      "les résultats.", "temps moyen Young / φ/K* / sans checkpoint pour 15 à 240 unités", "nouveau",
      "tests_checkpoint:ck_v2", previous="CK-V2"),
    T("CK-10", "CK", "validation", "Validité du modèle analytique H(K)",
      "Délimiter le domaine où le modèle analytique prédit correctement le temps de complétion (grille η × p).",
      "écart relatif (%) entre H(K*) et la simulation", "article (Table 11), étendu",
      "tests_checkpoint:ck_v1", previous="CK-V1"),
    T("CK-11", "CK", "analyse", "Carte de rentabilité du checkpoint",
      "Situer la solution pour des pannes réalistes : gain selon le MTBF (20 s à 24 h) et la durée de la tâche "
      "(30 s à 24 h).", "gain (%) selon MTBF, durée de la tâche et φc ; vérification Monte-Carlo", "nouveau",
      "tests_realisme:ck_r1", previous="CK-R1"),
    # ===================================================================== GC : GP + checkpointing
    T("GC-01", "GC", "mesure", "Coût réel de sauvegarde et de restauration de l'état GP",
      "Remplacer le φc supposé (0,5 s) par une mesure : taille de l'état GP et temps réels de sauvegarde, de "
      "transfert et de restauration sur la machine.", "taille (Ko), sauvegarde, restauration, transfert (ms), "
      "durée d'une génération", "nouveau", "tests_realisme:gc_m1", previous="GC-M1"),
    T("GC-02", "GC", "normal", "GP checkpointé sans panne",
      "Chiffrer le surcoût des sauvegardes sur GP quand rien ne tombe et vérifier que la loi produite est "
      "identique à celle obtenue sans checkpoint.", "temps CVM, checkpoints, surcoût (%), loi identique",
      "nouveau", "tests_gp_checkpoint:gc_n1", previous="GC-N1"),
    T("GC-03", "GC", "validation", "Exactitude de la reprise de GP",
      "Prouver qu'après rollbacks et redémarrages, sous pannes fréquentes, GP retrouve exactement la loi et le θ "
      "de l'exécution sans panne.", "loi et θ identiques, cohérence du comptage des évaluations (verdict)",
      "nouveau (abstract de l'article)", "tests_gp_checkpoint:gc_v1", previous="GC-V1"),
    T("GC-04", "GC", "pannes", "GP sous pannes : configuration de référence",
      "Mesurer le bénéfice principal annoncé par l'article : réduction du temps CVM et des évaluations "
      "recalculées, sur des runs appariés (sans checkpoint, Young, une sauvegarde par génération).",
      "temps CVM, évaluations recalculées, travail perdu, gains appariés, distribution, loi identique",
      "article (abstract : 56,73 % et 92,34 %)", "tests_gp_checkpoint:gc_f1", previous="GC-F1"),
    T("GC-05", "GC", "pannes", "GP sous pannes : taux de panne et distribution",
      "Montrer comment le gain évolue avec η et comment le checkpoint supprime les pires cas (médiane, "
      "centiles, pire run).", "temps CVM, évaluations recalculées, gains, centiles", "nouveau",
      "tests_gp_checkpoint:gc_f2", previous="GC-F2"),
    T("GC-06", "GC", "pannes", "GP sous pannes : durée de l'optimisation",
      "Isoler l'effet de la durée de l'optimisation (arrêt par stagnation désactivé) : à partir de quelle "
      "durée relative au MTBF le checkpoint de GP est rentable.", "gain en temps et en évaluations selon la durée",
      "nouveau", "tests_gp_checkpoint:gc_f3", previous="GC-F3"),
    T("GC-07", "GC", "pannes", "GP sous pannes : restaurations échouées",
      "Mesurer pour GP l'effet d'une restauration non fiable et vérifier la correction de la reprise dans ce cas.",
      "temps CVM, restaurations échouées, gains", "nouveau", "tests_gp_checkpoint:gc_f4", previous="GC-F4"),
    T("GC-08", "GC", "pannes", "GP sous pannes : coût de sauvegarde",
      "Situer le seuil de coût de sauvegarde au-delà duquel checkpointer GP n'est plus rentable.",
      "temps CVM, sauvegardes interrompues, gains", "nouveau", "tests_gp_checkpoint:gc_f5", previous="GC-F5"),
    T("GC-09", "GC", "pannes", "Checkpoint contre redondance",
      "Comparer le checkpoint aux solutions classiques (CVM de secours à chaud, réplication active) en temps "
      "et en ressources consommées, faute de travail publié comparable.",
      "temps CVM, gain, CVM·s consommées, évaluations recalculées", "nouveau",
      "tests_realisme:gc_f6", previous="GC-F6"),
    T("GC-10", "GC", "pannes", "Effet du checkpoint sur la commande en boucle fermée",
      "Traduire le gain de calcul en qualité de commande : erreur de suivi supplémentaire due au délai de "
      "déploiement de la loi GP (loi de repli jusqu'au déploiement), avec et sans checkpoint.",
      "erreur de suivi supplémentaire (IAE), gain apparié, 99ᵉ centile, selon η", "nouveau (section 5.5)",
      "tests_complements:gc_b1", ["GC-05"], "GC-B1"),
    T("GC-11", "GC", "pannes", "Ré-optimisation après un changement du procédé",
      "Évaluer le scénario complet de l'article : le procédé change, l'ancienne loi se dégrade, GP ré-optimise "
      "la loi sur une CVM qui tombe en panne ; mesurer le temps jusqu'au déploiement et l'erreur de suivi "
      "cumulée, avec et sans checkpoint.",
      "θ ancienne / nouvelle loi, temps CVM, erreur de suivi supplémentaire, gains appariés",
      "nouveau", "tests_complements:gc_reopt", ["GP-01"]),
    # ===================================================================== AR : protocole de l'article
    T("AR-01", "AR", "réplication", "Génération de la loi (Table 3)",
      "Rejouer la génération de la Table 3 (GP graine 43, population 40, 50 générations ; PID-DE) et comparer "
      "aux valeurs publiées.", "θ GP, θ PID-DE, loi obtenue", "article (Table 3, éq. 21)",
      "tests_article:ar_t3", previous="AR-T3"),
    T("AR-02", "AR", "réplication", "Performance nominale (Table 4, Fig. 11)",
      "Vérifier que le simulateur reproduit la Table 4 (PID, PID-DE, loi GP (21) sur 10 s).",
      "IAE, ISE, dépassement, montée, réponse, erreur finale, Eσ ; courbes σ(t)", "article (Table 4, Fig. 11)",
      "tests_article:ar_t4", ["AR-01"], "AR-T4"),
    T("AR-03", "AR", "réplication", "Perturbation à 6 s (Table 5, Fig. 12)",
      "Vérifier que le simulateur reproduit la Table 5 (choc de −0,5 à 6 s, simulation de 12 s).",
      "temps de récupération, écart maximal, IAE après", "article (Table 5, Fig. 12)",
      "tests_article:ar_t5", ["AR-01"], "AR-T5"),
    T("AR-04", "AR", "réplication", "Bruit de mesure 10 % (Table 6, Fig. 13)",
      "Vérifier que le simulateur reproduit la Table 6 (bruit 0,1, 5 tirages, moyenne ± écart-type).",
      "ISE, chatter, Eσ", "article (Table 6, Fig. 13)", "tests_article:ar_t6", ["AR-01"], "AR-T6"),
    T("AR-05", "AR", "réplication", "Avec et sans checkpoint (Table 7, Fig. 14)",
      "Vérifier que le simulateur reproduit la Table 7 (200 runs Monte-Carlo, graine 7).",
      "temps moyen, gain", "article (Table 7, Fig. 14)", "tests_article:ar_t7", previous="AR-T7"),
    T("AR-06", "AR", "réplication", "Taux de panne (Table 8, Fig. 15)",
      "Vérifier que le simulateur reproduit la Table 8 (η ∈ {0 ; 0,01 ; 0,05}).",
      "K*, Iopt, H(K*), MC avec et sans checkpoint", "article (Table 8, Fig. 15)", "tests_article:ar_t8",
      previous="AR-T8"),
    T("AR-07", "AR", "réplication", "Coût de sauvegarde (Table 9, Fig. 16)",
      "Vérifier que le simulateur reproduit la Table 9 (φc de 0,1 à 10 s).", "K*, Iopt, MC K*, MC Young, gain",
      "article (Table 9, Fig. 16)", "tests_article:ar_t9", previous="AR-T9"),
    T("AR-08", "AR", "réplication", "Fiabilité de la restauration (Table 10, Fig. 17)",
      "Vérifier que le simulateur reproduit la Table 10 (p de 0 à 1).", "H(K*), MC avec et sans, travail perdu, gain",
      "article (Table 10, Fig. 17)", "tests_article:ar_t10", previous="AR-T10"),
    T("AR-09", "AR", "réplication", "Modèle contre Monte-Carlo (Table 11, Fig. 18)",
      "Vérifier que le simulateur reproduit la Table 11 (quatre configurations).", "H(K*), MC, ΔH",
      "article (Table 11, Fig. 18)", "tests_article:ar_t11", previous="AR-T11"),
]


DOMAINS = {"GP": "Article — GP (génération des lois)", "CK": "Article — checkpointing (tâche générique)",
           "GC": "Article — GP + checkpointing", "AR": "Article — reproduction des tables de l'article"}
