"""Plan de tests d'EdgeControl : 68 tests en deux parties, traçables jusqu'aux questions de recherche.

Partie I — campagne de l'article (41 tests, axes GP, CK, GC, AR), conservée sans modification
(catalog_article.py) : elle produit les résultats de la section 5 de l'article.
Partie II — campagne « GP et ses variantes » (27 tests, axes A à F), décrite ci-dessous.

Contexte. La loi de commande est générée et ré-optimisée en ligne par GP sur une CVM, avec checkpoints
en SVM (article). GP standard est conservé sans modification ; trois enrichissements sont proposés pour
répondre à ses limites connues, et la solution retenue sera choisie au vu de cette campagne :
  M — métaheuristique : évolution différentielle (DE) sur les constantes des meilleures lois (GP mémétique) ;
  R — apprentissage par renforcement : choix en ligne du profil d'opérateurs (bandit ε-glouton) ;
  C — raisonnement à base de cas (CBL) : population initiale issue des lois des plants les plus proches.
Huit configurations : GP, GP-M, GP-R, GP-C, GP-MR, GP-MC, GP-CR, GP-MCR (voir variants.py).

Axes : A référence · B qualité et fiabilité de la recherche · C robustesse des lois · D ré-optimisation
en ligne · E compatibilité avec le checkpointing · F coût, comparaison statistique et choix.

Traçabilité. Chaque test porte : la question de recherche (Q0–Q6), les hypothèses (H-M, H-R, H-C, H-X, H-K)
et les limites de GP (L1–L5) qu'il éclaire, son but, ses mesures, son critère de réussite, ses dépendances
et ses sorties. La matrice de traçabilité est générée par plan_markdown() et reprise dans le rapport.
"""
import importlib
from dataclasses import dataclass, field

QUESTIONS = {
    "QA": "Les résultats de l'article (section 5 : génération des lois, checkpointing, GP + checkpointing, "
          "tables de l'article) sont-ils reproduits par le simulateur actuel, qui contient les variantes ?",
    "Q0": "Le GP de l'article, conservé sans modification, est-il reproduit et constitue-t-il une référence fiable ?",
    "Q1": "Une variante produit-elle de meilleures lois que GP, à configuration égale et à budget d'évaluations égal ?",
    "Q2": "Une variante rend-elle la recherche plus fiable : moins de dispersion entre exécutions, de stagnation "
          "et de croissance inutile des arbres (bloat) ?",
    "Q3": "Les lois produites par les variantes restent-elles au moins aussi robustes que celles de GP ?",
    "Q4": "Une variante accélère-t-elle la ré-optimisation en ligne de la loi après un changement du procédé ?",
    "Q5": "Les variantes restent-elles compatibles avec le checkpointing : reprise exacte, état sauvegardé, gain ?",
    "Q6": "À quel coût de calcul, et quelle solution retenir ?",
}
HYPOTHESES = {
    "H-M": "La DE sur les constantes (M) abaisse θ, au prix d'évaluations supplémentaires (limite L2).",
    "H-R": "Le choix des opérateurs par RL (R) réduit la stagnation et la dispersion à budget égal (L1, L3).",
    "H-C": "L'initialisation à base de cas (C) réduit le démarrage à froid quand des cas proches existent, "
           "sans transfert négatif quand ils sont éloignés (L5).",
    "H-X": "Les enrichissements sont complémentaires : une combinaison fait au moins aussi bien que le meilleur seul.",
    "H-K": "Toutes les variantes gardent une reprise exacte et le gain du checkpointing de l'article.",
}
LIMITS = {
    "L1": "convergence prématurée et stagnation de la population",
    "L2": "réglage imprécis des constantes numériques (GP les modifie par mutations aveugles)",
    "L3": "forte variabilité entre exécutions (initialisation et opérateurs aléatoires)",
    "L4": "croissance des arbres sans gain de qualité (bloat)",
    "L5": "démarrage à froid et coût des évaluations de θ (simulation du procédé)",
}


@dataclass
class TestSpec:
    id: str
    domain: str          # A, B, C, D, E, F
    case: str            # référence, validation, qualité, robustesse, ré-optimisation, pannes, mesure, décision
    title: str
    objective: str       # but du test
    measures: str
    origin: str          # description du protocole
    runner: str          # "module:fonction"
    depends: list = field(default_factory=list)
    previous: str = ""   # partie II : test équivalent de la partie I (GP seul) ; partie I : ancien identifiant
    part: str = "II"     # I = campagne de l'article, II = GP et ses variantes
    question: str = ""
    hypotheses: list = field(default_factory=list)
    limits: list = field(default_factory=list)
    criterion: str = ""  # critère de réussite / de décision
    outputs: str = "data.csv, summary.json, summary.md, graphiques"

    def run(self, profile, jobs):
        mod, fn = self.runner.split(":")
        return getattr(importlib.import_module(f"campaign.{mod}"), fn)(self, profile, jobs)


T = TestSpec
CATALOG = [
    # ===================================================================== A : référence
    T("A-01", "A", "référence", "Ligne de base : GP standard de l'article",
      "Établir la référence de toute la campagne : GP de l'article, sans aucune modification, sur 30 graines "
      "(population 40, 50 générations), comparé au PID optimisé par évolution différentielle (PID-DE).",
      "θ, IAE, dépassement, erreur finale, énergie ∫σ², chatter, évaluations, générations, raison d'arrêt",
      "plant masse-ressort de l'article (m = 1, k = 2, c = 0,3), graines 43 à 72, PID-DE de même budget",
      "tests_reference:a01", previous="GP-01", question="Q0",
      criterion="θ médian de GP du même ordre que la campagne précédente (GP-01) ; toutes les lois exécutables"),
    T("A-02", "A", "validation", "Non-régression du GP standard",
      "Vérifier que l'ajout des variantes ne modifie pas GP : la fabrique make_engine('standard') et le moteur "
      "hybride sans enrichissement donnent, graine par graine, exactement la même loi et le même θ que le GPEngine "
      "d'origine.", "loi et θ identiques (verdict par graine)",
      "mêmes graines que A-01 ; trois chemins de code comparés", "tests_reference:a02", question="Q0",
      criterion="100 % des graines identiques (sinon la campagne est invalide)"),
    T("A-03", "A", "référence", "Constitution de la base de cas (SVM)",
      "Construire la base de cas utilisée par C : plants historiques du même type (m, k, c tirés à ×/÷ 1,5 du "
      "nominal), une loi GP standard et les 10 meilleures lois de la population finale par plant, stockées en "
      "JSON comme dans une SVM.", "nombre de cas, θ de chaque cas, distance au procédé nominal, taille (Ko)",
      "20 plants historiques (graine 2024), GP standard graine 43", "tests_reference:a03", question="Q4",
      hypotheses=["H-C"], limits=["L5"], criterion="base complète ; aucun cas identique au procédé nominal",
      outputs="casebase.json, data.csv, summary, graphique des distances"),
    # ===================================================================== B : qualité et fiabilité
    T("B-01", "B", "qualité", "Qualité nominale des lois par variante (ablation)",
      "Comparer les huit configurations (GP et ses variantes seules ou combinées) dans les conditions de "
      "l'article : même population, mêmes générations, même arrêt par stagnation, mêmes graines.",
      "θ, IAE, dépassement, erreur finale, énergie, chatter, évaluations, temps de calcul ; lois (laws.json)",
      "8 configurations × 30 graines appariées, plant nominal, base de cas A-03",
      "tests_qualite:b01", ["A-01", "A-03"], question="Q1", hypotheses=["H-M", "H-R", "H-C", "H-X"],
      limits=["L1", "L2"], criterion="variante meilleure si θ médian plus bas et Wilcoxon apparié p < 0,05 (F-02)"),
    T("B-02", "B", "qualité", "Convergence à budget d'évaluations égal",
      "Rendre la comparaison équitable : chaque configuration dispose du même nombre d'évaluations de θ (3 000), "
      "arrêt par stagnation désactivé ; courbe θ(évaluations) et nombre d'évaluations pour atteindre une cible.",
      "θ final, θ(évaluations) médian, aire sous la courbe, évaluations pour atteindre la cible θ*",
      "cible θ* = θ médian de GP en A-01 ; 8 configurations × 30 graines", "tests_qualite:b02", ["A-01", "A-03"],
      question="Q1", hypotheses=["H-M", "H-R", "H-C"], limits=["L1", "L5"],
      criterion="à budget égal, θ final plus bas ou cible atteinte avec ≥ 20 % d'évaluations en moins"),
    T("B-03", "B", "qualité", "Fiabilité : dispersion entre exécutions et pire cas",
      "Mesurer la limite L3 : dispersion de θ entre graines, pire run, probabilité d'obtenir une loi de bonne "
      "qualité, à partir des runs de B-01.",
      "écart-type, écart interquartile, 90ᵉ centile et pire θ, P(θ ≤ θ*), taux d'arrêt par stagnation",
      "réanalyse de B-01", "tests_qualite:b03", ["B-01"], question="Q2", hypotheses=["H-R", "H-C"],
      limits=["L1", "L3"], criterion="écart interquartile et 90ᵉ centile plus bas que GP"),
    T("B-04", "B", "qualité", "Sensibilité aux hyperparamètres des variantes",
      "Vérifier que le gain d'une variante ne tient pas à un réglage particulier : un paramètre varié à la fois "
      "autour du réglage nominal (M : période et budget DE ; R : exploration ε ; C : nombre de cas k et part de "
      "la population issue des cas).", "θ médian et évaluations pour chaque réglage",
      "M : période {2, 5, 10}, budget {30, 60, 120} ; R : ε {0,05 ; 0,15 ; 0,3} ; C : k {1, 3, 5}, "
      "part {0,25 ; 0,5 ; 0,75}", "tests_qualite:b04", ["A-03"], question="Q1",
      hypotheses=["H-M", "H-R", "H-C"], criterion="conclusion de B-01 inchangée sur toute la plage"),
    T("B-05", "B", "qualité", "Effet du budget de calcul",
      "Situer l'intérêt des variantes selon la puissance disponible sur la CVM : budgets d'évaluations de "
      "500 à 4 000 pour GP et les variantes seules et complète.", "θ médian ± IC95 selon le budget",
      "budgets {500, 1000, 2000, 4000} évaluations ; GP, GP-M, GP-R, GP-C, GP-MCR", "tests_qualite:b05",
      ["A-03"], question="Q1", hypotheses=["H-M", "H-R", "H-C"], limits=["L5"],
      criterion="budget minimal à partir duquel une variante est meilleure que GP"),
    T("B-06", "B", "qualité", "Complexité des lois (bloat) et lisibilité",
      "Mesurer la limite L4 : taille, profondeur et nombre de constantes des lois produites, rapportés à leur "
      "qualité ; une loi plus courte est plus facile à vérifier et à déployer.",
      "nœuds, profondeur, constantes, θ par nœud", "réanalyse des lois de B-01", "tests_qualite:b06", ["B-01"],
      question="Q2", limits=["L4"], criterion="taille médiane non supérieure à GP à qualité égale ou meilleure"),
    # ===================================================================== C : robustesse des lois
    T("C-01", "C", "robustesse", "Robustesse au bruit de mesure",
      "Vérifier que les lois des variantes ne gagnent pas en θ au prix d'une commande plus agitée sous bruit.",
      "IAE, énergie, chatter, erreur finale pour un bruit de 0 à 0,1", "lois de B-01 ; bruit {0 ; 0,02 ; 0,05 ; 0,1}",
      "tests_robustesse:c01", ["B-01"], previous="GP-04", question="Q3",
      criterion="dégradation sous bruit non supérieure à celle de GP"),
    T("C-02", "C", "robustesse", "Rejet de perturbation",
      "Mesurer le retour à la consigne après un choc sur la position en régime établi.",
      "temps de retour dans la bande des 5 %, écart maximal, IAE après le choc",
      "lois de B-01 ; chocs {0,2 ; 0,5 ; 1} à t = 10 s, simulation de 25 s", "tests_robustesse:c02", ["B-01"],
      previous="GP-05", question="Q3", criterion="temps de retour non supérieur à celui de GP"),
    T("C-03", "C", "robustesse", "Tolérance au retard réseau de l'edge",
      "Mesurer la tolérance des lois au retard aller-retour plant–CVM.",
      "IAE, dépassement, part de lois instables", "lois de B-01 ; retard {0, 50, 100, 200, 400} ms",
      "tests_robustesse:c03", ["B-01"], previous="GP-08", question="Q3",
      criterion="part de lois instables à 200 ms non supérieure à GP"),
    T("C-04", "C", "robustesse", "Sensibilité aux variations du procédé",
      "Mesurer la dégradation d'une loi apprise sur le procédé nominal quand m, k ou c changent "
      "(motive la ré-optimisation en ligne de l'axe D).", "θ, IAE, part de lois divergentes",
      "lois de B-01 ; m, k, c × {0,5 ; 0,75 ; 1,5 ; 2}", "tests_robustesse:c04", ["B-01"], previous="GP-07",
      question="Q3", criterion="θ relatif non supérieur à GP"),
    T("C-05", "C", "robustesse", "Stabilité sur un horizon long",
      "Vérifier que les lois, optimisées sur 10 s, restent stables sur 200 s (une loi qui dérive ne doit pas "
      "être déployée).", "erreur moyenne des 10 dernières secondes à 10 s et à 200 s, part de lois instables",
      "lois de B-01 ; critère : erreur à 200 s ≤ max(0,2 ; 3 × erreur à 10 s)", "tests_robustesse:c05",
      ["B-01"], question="Q3", criterion="part de lois stables non inférieure à GP"),
    T("C-06", "C", "robustesse", "Généralité sur d'autres procédés",
      "Vérifier que les constats valent pour d'autres procédés : moteur à courant continu, procédé instable, "
      "réservoir non linéaire (GP et variantes seules, sans base de cas pour ces procédés).",
      "θ, IAE, dépassement, énergie, divergences", "3 procédés × GP, GP-M, GP-R, GP-MR × 10 graines",
      "tests_robustesse:c06", previous="GP-09", question="Q1", hypotheses=["H-M", "H-R"],
      criterion="classement des variantes identique sur au moins 2 procédés sur 3"),
    # ===================================================================== D : ré-optimisation en ligne
    T("D-01", "D", "ré-optimisation", "Ré-optimisation après un changement du procédé",
      "Reproduire le scénario de l'article (section 4.1) : le procédé change (raideur doublée), la loi en place se "
      "dégrade, GP ré-optimise. Comparer le démarrage à froid, le démarrage depuis la population stockée "
      "(article) et l'initialisation à base de cas, avec et sans M et R.",
      "θ après G générations, évaluations pour retrouver la qualité de la loi d'origine, θ de l'ancienne loi",
      "k : 2 → 4 ; stratégies froid / population stockée / CBL ; 8 configurations ; 30 runs",
      "tests_reopt:d01", ["A-03"], previous="GC-11", question="Q4", hypotheses=["H-C", "H-M", "H-R"],
      limits=["L5"], criterion="évaluations jusqu'à la cible réduites d'au moins 20 % par rapport au froid"),
    T("D-02", "D", "ré-optimisation", "Proximité des cas et transfert négatif",
      "Mesurer comment l'intérêt de C dépend de la distance entre le nouveau procédé et les cas de la base, "
      "et détecter un éventuel transfert négatif (cas éloignés qui ralentissent la recherche).",
      "θ final et évaluations jusqu'à la cible selon la distance du cas le plus proche",
      "procédés cibles à distance croissante de la base (×1,1 à ×3 sur k) ; GP contre GP-C",
      "tests_reopt:d02", ["A-03"], question="Q4", hypotheses=["H-C"], limits=["L5"],
      criterion="aucun transfert négatif significatif ; distance au-delà de laquelle C n'apporte plus rien"),
    T("D-03", "D", "ré-optimisation", "Taille de la base de cas",
      "Mesurer le gain de C selon le nombre de cas disponibles (base qui se remplit au fil de l'exploitation).",
      "θ final et évaluations jusqu'à la cible pour 0, 1, 3, 5, 10, 20 cas", "sous-bases de A-03 ; GP-C",
      "tests_reopt:d03", ["A-03"], question="Q4", hypotheses=["H-C"], limits=["L5"],
      criterion="gain croissant puis stable avec la taille de la base"),
    T("D-04", "D", "ré-optimisation", "Cycle complet en ligne : déclenchement, ré-optimisation, remplacement",
      "Évaluer de bout en bout le mécanisme de l'article par variante : détection de la dégradation (seuil sur "
      "l'erreur de suivi), ré-optimisation sur la CVM (durée = évaluations × 0,0125 s), règle de remplacement "
      "(nouvelle loi déployée seulement si meilleure et stable sur un horizon long).",
      "temps de détection, temps jusqu'au déploiement, erreur de suivi supplémentaire, lois rejetées",
      "changement k : 2 → 4 à t = 0 ; 8 configurations × 30 runs", "tests_reopt:d04", ["A-03"],
      question="Q4", hypotheses=["H-C", "H-M", "H-R", "H-X"],
      criterion="erreur de suivi supplémentaire plus basse que GP (Wilcoxon apparié)"),
    T("D-05", "D", "ré-optimisation", "Sensibilité du déclencheur de la ré-optimisation",
      "Régler le déclencheur de l'article (éq. trigger) : pour une fenêtre W et un seuil θ_th = (1 + τ) × coût au "
      "déploiement, mesurer le délai de détection d'un changement du procédé et les fausses alertes sans "
      "changement, sans puis avec bruit de mesure.",
      "taux et délai de détection, taux de fausses alertes, sans et avec bruit de mesure 0,1",
      "k : 2 → 4 ; W ∈ {100 ; 200 ; 400} pas, τ ∈ {0,1 ; 0,2 ; 0,5} ; loi GP standard, 30 runs",
      "tests_reopt:d05", [], question="Q4",
      criterion="réglage de D-04 (W = 200, τ = 0,2) : détection 100 % et fausses alertes sous bruit ≤ 5 %"),
    # ===================================================================== E : checkpointing
    T("E-01", "E", "validation", "Exactitude de la reprise par variante",
      "Prouver qu'après rollbacks et redémarrages, sous pannes fréquentes (η = 0,2 s⁻¹), chaque variante retrouve "
      "exactement la loi et le θ de l'exécution sans panne (état du bandit RL et de la DE compris), avec des "
      "restaurations fiables (p = 1) puis non fiables (p = 0,5).", "loi et θ identiques, évaluations utiles identiques",
      "8 configurations × 10 graines × p ∈ {1 ; 0,5}", "tests_checkpoint_variantes:e01", ["A-03"],
      previous="GC-03", question="Q5", hypotheses=["H-K"], criterion="100 % des runs identiques (bloquant)"),
    T("E-02", "E", "mesure", "Taille et coût de l'état sauvegardé",
      "Mesurer ce que chaque variante ajoute à l'état GP sauvegardé en SVM (table Q du bandit, journal des "
      "actions) et les temps réels de sérialisation, sauvegarde et restauration.",
      "taille (Ko), sérialisation, sauvegarde, restauration (ms), durée simulée d'une génération",
      "8 configurations ; état après 1, 10 et 50 générations", "tests_checkpoint_variantes:e02", ["A-03"],
      previous="GC-01", question="Q5", hypotheses=["H-K"], criterion="surcoût d'état ≤ 10 % de l'état GP"),
    T("E-03", "E", "pannes", "Gain du checkpoint sous pannes par variante",
      "Vérifier que le bénéfice principal de l'article (temps CVM et évaluations recalculées réduits) est "
      "conservé pour chaque variante, avec une durée d'unité proportionnelle aux évaluations réellement faites.",
      "temps CVM, évaluations recalculées, gains appariés sans checkpoint / Young / une sauvegarde par génération",
      "η = 0,05 ; φc = 0,5 ; p = 0,9 ; 8 configurations × 100 runs appariés", "tests_checkpoint_variantes:e03",
      ["A-03"], previous="GC-04", question="Q5", hypotheses=["H-K"],
      criterion="gain du checkpoint significatif (IC95 > 0) pour toutes les variantes"),
    T("E-04", "E", "pannes", "Ré-optimisation sous pannes",
      "Combiner D et E : la ré-optimisation après un changement du procédé s'exécute sur une CVM qui tombe en "
      "panne ; temps jusqu'au déploiement par variante, avec et sans checkpoint.",
      "temps jusqu'au déploiement, pannes, évaluations recalculées, gains appariés",
      "k : 2 → 4 ; η = 0,05 ; stratégies sans checkpoint / Young ; 8 configurations", "tests_checkpoint_variantes:e04",
      ["A-03"], question="Q5", hypotheses=["H-K", "H-C"],
      criterion="variante + checkpoint plus rapide que GP + checkpoint"),
    # ===================================================================== F : coût et décision
    T("F-01", "F", "mesure", "Coût de calcul des variantes",
      "Chiffrer le prix des enrichissements : évaluations, temps réel et temps CVM simulé par run, part des "
      "évaluations consommées par la DE, surcoût relatif à GP.",
      "évaluations, temps réel (s), temps CVM simulé (s), part DE (%), surcoût (%)", "réanalyse de B-01",
      "tests_decision:f01", ["B-01"], question="Q6", limits=["L5"], criterion="surcoût ≤ ×2 par rapport à GP"),
    T("F-02", "F", "décision", "Comparaison statistique avec GP",
      "Décider sans ambiguïté si chaque variante est meilleure, équivalente ou moins bonne que GP : tests de "
      "Wilcoxon appariés par graine (correction de Holm) et taille d'effet (δ de Cliff) sur les critères clés.",
      "p ajustés, δ de Cliff, verdict par critère (θ nominal, θ à budget égal, IAE sous bruit, ré-optimisation)",
      "B-01, B-02, C-01, D-04", "tests_decision:f02", ["B-01", "B-02", "C-01", "D-04"], question="Q6",
      hypotheses=["H-M", "H-R", "H-C", "H-X"], criterion="seuil α = 0,05 après correction de Holm"),
    T("F-03", "F", "décision", "Synthèse multicritère et choix de la solution",
      "Choisir la solution à retenir : score multicritère pondéré (qualité, fiabilité, robustesse, "
      "ré-optimisation, coût) sous contraintes éliminatoires (reprise exacte E-01, stabilité C-05, surcoût F-01).",
      "score par critère et global, classement, solution retenue et justification",
      "poids : qualité 0,30 ; ré-optimisation 0,25 ; fiabilité 0,15 ; robustesse 0,15 ; coût 0,15",
      "tests_decision:f03", ["B-01", "B-02", "B-03", "C-01", "C-05", "D-04", "E-01", "F-01", "F-02"],
      question="Q6", hypotheses=["H-X"],
      criterion="solution retenue = meilleur score parmi les variantes admissibles ; GP si aucune ne l'est"),
]

VARIANT_TESTS = CATALOG

# ---------------------------------------------------------------------- partie I : campagne de l'article
from . import catalog_article as _art  # noqa: E402

ARTICLE_CRITERIA = {
    "GP": "valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)",
    "CK": "mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5",
    "GC": "reprise exacte ; gains du checkpoint cohérents avec la section 5",
    "AR": "écart aux tables de l'article expliqué valeur par valeur",
}
ARTICLE_TESTS = [TestSpec(id=t.id, domain=t.domain, case=t.case, title=t.title, objective=t.objective,
                          measures=t.measures, origin=t.origin, runner=t.runner, depends=list(t.depends),
                          previous=t.previous, part="I", question="QA", criterion=ARTICLE_CRITERIA[t.domain],
                          outputs="data.csv, summary.json, summary.md, graphiques")
                 for t in _art.CATALOG]
CATALOG = ARTICLE_TESTS + VARIANT_TESTS
BY_ID = {t.id: t for t in CATALOG}
DOMAINS = {**_art.DOMAINS,
           "A": "Référence : GP de l'article", "B": "Qualité et fiabilité de la recherche",
           "C": "Robustesse des lois produites", "D": "Ré-optimisation en ligne",
           "E": "Compatibilité avec le checkpointing", "F": "Coût, comparaison statistique et choix"}
PARTS = {"I": ("Partie I — campagne de l'article", ["GP", "CK", "GC", "AR"]),
         "II": ("Partie II — GP et ses variantes", ["A", "B", "C", "D", "E", "F"])}


def resolve(ids=None, domains=None):
    """Tests demandés + leurs dépendances, dans l'ordre du catalogue."""
    wanted = set()
    for t in CATALOG:
        if (not ids and not domains) or (ids and t.id in ids) or (domains and t.domain in domains):
            wanted.add(t.id)
    unknown = set(ids or []) - set(BY_ID)
    if unknown:
        raise SystemExit(f"Tests inconnus : {', '.join(sorted(unknown))}")
    stack = list(wanted)
    while stack:
        for dep in BY_ID[stack.pop()].depends:
            if dep not in wanted:
                wanted.add(dep)
                stack.append(dep)
    return [t for t in CATALOG if t.id in wanted]


def traceability():
    """Matrice de traçabilité : {question: [tests]}, {hypothèse: [tests]}, {limite: [tests]}."""
    q = {k: [t.id for t in CATALOG if t.question == k] for k in QUESTIONS}
    h = {k: [t.id for t in CATALOG if k in t.hypotheses] for k in HYPOTHESES}
    lim = {k: [t.id for t in CATALOG if k in t.limits] for k in LIMITS}
    return q, h, lim


def plan_markdown():
    """Plan de tests lisible (Markdown) généré à partir du catalogue."""
    q, h, lim = traceability()
    lines = ["# Plan de tests d'EdgeControl", "",
             f"{len(CATALOG)} tests en deux parties. Partie I : les {len(ARTICLE_TESTS)} tests de la campagne de "
             f"l'article (section 5), conservés sans modification. Partie II : {len(VARIANT_TESTS)} tests « GP et ses "
             "variantes » — GP standard est conservé sans modification ; les variantes M (métaheuristique DE), "
             "R (apprentissage par renforcement) et C (base de cas) sont évaluées seules et combinées, et la "
             "solution est choisie à la fin (F-03).", "",
             "## Questions de recherche", ""]
    lines += [f"- **{k}** — {v} → {', '.join(q[k])}" for k, v in QUESTIONS.items()]
    lines += ["", "## Hypothèses", ""] + [f"- **{k}** — {v} → {', '.join(h[k])}" for k, v in HYPOTHESES.items()]
    lines += ["", "## Limites connues de GP visées", ""] + \
             [f"- **{k}** — {v} → {', '.join(lim[k])}" for k, v in LIMITS.items()]
    lines += [""]
    for part, (plabel, doms) in PARTS.items():
        lines += [f"# {plabel}", ""]
        for dom in doms:
            label = DOMAINS[dom]
            tests = [t for t in CATALOG if t.domain == dom]
            lines += [f"## {dom} — {label} ({len(tests)} tests)", ""]
            for t in tests:
                lines += [f"### {t.id} — {t.title}", "",
                          f"- **But** : {t.objective}",
                          f"- **Question / hypothèses / limites** : {t.question} / "
                          f"{', '.join(t.hypotheses) or '—'} / {', '.join(t.limits) or '—'}",
                          f"- **Protocole** : {t.origin}",
                          f"- **Mesures** : {t.measures}",
                          f"- **Critère** : {t.criterion}",
                          f"- **Dépend de** : {', '.join(t.depends) if t.depends else '—'}"
                          + ((f" · équivalent pour GP seul dans la partie I : {t.previous}" if t.part == "II"
                              else f" · ancien identifiant : {t.previous}") if t.previous else ""),
                          f"- **Sorties** : {t.outputs}", ""]
    return "\n".join(lines)
