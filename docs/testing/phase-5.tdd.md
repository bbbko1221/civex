# CIVEX v2 — Phase 5 : BPDE branché sur l'appel d'offres

Branche : `phase-0-reconstruction` — Date : 2026-12-10

Objectif : comparer un BPDE et une offre, produire un rapport vérifiable.
Critère d'acceptation : « Un fichier réel produit un rapport vérifié à la main. »

## Résultats des commandes

| Commande | Résultat |
|----------|----------|
| `python -m pytest -q` | **86 passed** (83 + 3 nouveaux) |
| `npx tsc --noEmit` | **0 erreur** |
| `npm run lint` | **0 erreur / 0 warning** |
| `npm run build` | **Compiled successfully** |
| `npm run test:e2e` | **24 passed** (dont 1 test BPDE) |

## Backend

- `POST /api/projects/{id}/steps/appel_d_offres/bpde/compare` : upload BPDE +
  offre, exécution de `src/core/math_engine.py`, export Excel dans
  `data/outputs`, réponse `summary`, `lines`, `report_filename`.
- `GET /api/projects/{id}/bpde/report/{filename}` : téléchargement du rapport
  (nom validé par expression régulière, pas de traversée de chemin).
- Écriture protégée par `can(write, projet, "appel_d_offres")` ; le technicien
  reçoit **403**. Lecture du rapport protégée par `can(read, …)`.

## Valeurs vérifiées à la main (fichiers réels)

`data/bpde_exemple.xlsx` + `data/offre_exemple.xlsx` :

| Indicateur | Valeur |
|------------|--------|
| Total estimé | 171 850,00 |
| Total proposé | 174 990,00 |
| Total recalculé | 175 190,00 |
| Erreurs de calcul | 1 (ligne 1.2 : 22 000 proposé vs 22 200 recalculé) |
| Écarts de quantité | 1 (ligne 1.1) |
| Écarts de prix unitaire | 1 (ligne 2.2) |
| Lignes supplémentaires | 1 (ligne 3.2) |
| Lignes conformes | 3 |

## Interface

- Carte « Contrôle du BPDE et de l'offre » sur l'étape **Appel d'offres** :
  deux fichiers, totaux estimé/proposé/recalculé, compteurs d'anomalies,
  tableau des lignes non conformes, téléchargement du rapport Excel.

## Ce qui reste à faire

- Classement multi-offres (formule mieux-disant) et pondérations.
- Persistance des rapports en base (aujourd'hui fichier Excel + métadonnées de
  réponse).
- Entrée OCR pour BPDE scannés (relève de la phase 6).
