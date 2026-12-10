"""Génération locale (simulée) d'un Cahier des Prescriptions Spéciales marocain.

Le document est produit à partir d'un modèle rédactionnel fixe et des données du
projet : ce n'est PAS une génération IA et il doit être validé par l'ingénieur.
"""
from __future__ import annotations

from datetime import date


def _money(value: float | None) -> str:
    if value is None or value <= 0:
        return "à préciser"
    return f"{value:,.2f} MAD".replace(",", " ")


def build_cps(
    *,
    project_name: str,
    location: str | None,
    maitre_ouvrage: str | None = None,
    reference: str | None = None,
    budget: float | None = None,
    delai_jours: int = 120,
) -> str:
    """Retourne un CPS complet (exemple réaliste) sous forme de texte."""
    mo = maitre_ouvrage or "Direction Provinciale de l'Équipement"
    lieu = location or "à préciser"
    ref = reference or "CPS-DEMO"
    today = date.today().strftime("%d/%m/%Y")
    budget_txt = _money(budget)

    return f"""CAHIER DES PRESCRIPTIONS SPÉCIALES (CPS)
Projet : {project_name}
Localisation : {lieu}
Maître d'ouvrage : {mo}
Référence : {ref}
Date : {today}
Montant estimé : {budget_txt}

AVERTISSEMENT — DOCUMENT GÉNÉRÉ PAR CIVEX (SIMULATION LOCALE)
Ce document est un exemple produit à partir d'un modèle rédactionnel. Il ne
remplace pas les pièces contractuelles officielles et doit être vérifié et validé
par l'ingénieur et le service des marchés avant toute utilisation.

──────────────────────────────────────────────────────────────────────────────

Article 1 — Objet du marché
Le présent cahier des prescriptions spéciales (CPS) définit les conditions
techniques, administratives et financières relatives à l'exécution des travaux
du projet « {project_name} » situé à {lieu}. Il complète le Cahier des Clauses
Administratives Générales applicables aux Travaux (CCAG-T) et s'inscrit dans le
cadre du décret n° 2-22-431 relatif aux marchés publics.

Article 2 — Consistance des travaux
Les travaux comprennent, sans que cette liste soit limitative :
- les installations de chantier et l'amenée-repliement du matériel ;
- les travaux de terrassement (déblais, remblais, purge, compactage) ;
- les ouvrages d'assainissement (dalots, buses, fossés, regards) ;
- la couche de fondation et la couche de base en matériaux granulaires ;
- la couche de roulement en béton bitumineux ;
- la signalisation horizontale et verticale ;
- les dispositifs de sécurité et de retenue ;
- les travaux de finition et la remise en état des accès.

Article 3 — Documents contractuels et ordre de priorité
En cas de contradiction, l'ordre de priorité suivant s'applique : (1) l'acte
d'engagement, (2) le présent CPS, (3) le CCAG-T, (4) le bordereau des prix et le
détail estimatif (BPDE), (5) les plans et notes de calcul, (6) le planning
contractuel.

Article 4 — Délais d'exécution
Le délai global d'exécution est fixé à {delai_jours} jours calendaires à compter
de la date de notification de l'ordre de service de commencement. L'entrepreneur
soumet, dans les quinze (15) jours suivant cette notification, un planning
détaillé conforme au délai contractuel.

Article 5 — Planning et coordination
L'entrepreneur fournit un planning d'exécution (diagramme de Gantt) et le met à
jour mensuellement. Les interfaces avec les concessionnaires (eau, électricité,
télécoms) sont coordonnées avec le maître d'ouvrage.

Article 6 — Prix et révision
Les prix sont réputés fermes pendant les six (6) premiers mois. Au-delà, ils
peuvent être révisés selon les formules du marché, sur la base des index du coût
des travaux routiers, sans dépassement du plafond réglementaire. Toute révision
nécessite un avenant signé.

Article 7 — Attachements
Les travaux sont constatés contradictoirement par des attachements signés par le
représentant du maître d'ouvrage et l'entrepreneur. Les quantités sont mesurées
selon les règles du BPDE ; toute quantité non attestée n'est pas rémunérée.

Article 8 — Décomptes et paiement
Les paiements sont effectués mensuellement sur présentation de décomptes
provisoires appuyés par les attachements, après contrôle des quantités et
validation du maître d'ouvrage. Le décompte final est établi après réception
provisoire.

Article 9 — Cautionnement
L'entrepreneur fournit un cautionnement définitif conformément au CCAG-T. Le
cautionnement provisoire est restitué après signature du marché et constitution
du cautionnement définitif.

Article 10 — Retenue de garantie
Une retenue de garantie de sept pour cent (7 %) est prélevée sur chaque décompte.
Elle est restituée après la réception définitive et la levée des réserves.

Article 11 — Assurances
L'entrepreneur souscrit une assurance responsabilité civile, une assurance
dommages aux ouvrages et une couverture des risques du personnel, valables
pendant toute la durée du chantier et le délai de garantie.

Article 12 — Pénalités de retard
En cas de retard non justifié, des pénalités journalières sont appliquées dans la
limite du plafond prévu par le marché. Elles peuvent être déduites des décomptes
ou du cautionnement. Le maître d'ouvrage peut également prononcer la résiliation
en cas de retard grave.

Article 13 — Sécurité et HSE
L'entrepreneur met en place un plan de prévention, une signalisation temporaire
de chantier, les équipements de protection individuelle et les mesures de
protection des riverains. Les obligations HSE restent contrôlées par les
responsables compétents et ne peuvent pas être validées automatiquement.

Article 14 — Protection de l'environnement
L'entrepreneur limite les nuisances (poussières, bruit, rejets), gère les déchets
de chantier et réhabilite les zones perturbées. Les aires de stockage et les
installations sont implantées en accord avec le maître d'ouvrage.

Article 15 — Contrôle de la qualité
Les matériaux et les couches de chaussée font l'objet d'essais conformément aux
normes en vigueur (compacité, granulométrie, teneur en liant, épaisseurs). Les
résultats des laboratoires sont soumis à l'approbation du maître d'ouvrage avant
poursuite des travaux.

Article 16 — Personnel et matériel
L'entrepreneur affecte au chantier un personnel qualifié et un matériel adapté.
Les conducteurs d'engins justifient des autorisations requises. L'encadrement
technique est présent de manière continue pendant l'exécution.

Article 17 — Sous-traitance
La sous-traitance est autorisée dans les conditions prévues par le marché. Tout
sous-traitant doit être déclaré et accepté par le maître d'ouvrage ; l'entrepreneur
principal reste responsable de l'ensemble des travaux.

Article 18 — Réception provisoire
La réception provisoire est prononcée après achèvement des travaux et levée des
réserves consignées au procès-verbal. Un délai de garantie d'un (1) an court à
compter de la réception provisoire.

Article 19 — Réception définitive
La réception définitive est prononcée après expiration du délai de garantie et
levée des réserves éventuelles. Elle donne lieu à la restitution de la retenue de
garantie et à la clôture administrative du marché.

Article 20 — Résiliation
En cas de manquement grave, le maître d'ouvrage peut prononcer la résiliation
dans les conditions du CCAG-T, après mise en demeure restée sans effet. Les
travaux exécutés sont réglés et les pénalités éventuelles appliquées.

Article 21 — Règlement des litiges
Les parties s'efforcent de régler les litiges à l'amiable. À défaut, le différend
est soumis aux instances compétentes conformément à la réglementation applicable
aux marchés publics.

Article 22 — Confidentialité et protection des données
Les documents du marché et les données de projet sont traités de manière
confidentielle. L'entrepreneur n'utilise les informations qu'aux fins d'exécution
du marché et protège les données auxquelles il a accès.

Article 23 — Dispositions finales
Toute modification du présent CPS fait l'objet d'un avenant signé par les parties.
Les documents générés par CIVEX doivent être relus et validés par l'ingénieur
avant diffusion. Le présent CPS est établi en deux exemplaires originaux.

──────────────────────────────────────────────────────────────────────────────

FIN DU DOCUMENT — Généré localement par CIVEX le {today}
"""
