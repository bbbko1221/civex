# CIVEX v2 — Phase 3 : workflow, documents, manquants, notifications

Branche : `phase-0-reconstruction` — Date : 2026-12-10

Objectif : exigences par étape, documents, moteur des éléments manquants et
notifications. Critère d'acceptation : « Une pièce retirée crée une alerte ;
ajoutée, elle la ferme. »

## Résultats des commandes

| Commande | Résultat |
|----------|----------|
| `python -m pytest -q` | **77 passed** (69 + 8 nouveaux) |
| `npx tsc --noEmit` | **0 erreur** |
| `npm run lint` | **0 erreur / 0 warning** |
| `npm run build` | **Compiled successfully** |
| `npm run test:e2e` | **22 passed** (dont 1 test de notifications) |
| `python -m backend.app.seed` | Exigences documentaires vérifiées |

## Modèle de données (ajouts)

- `requirements` : exigences par étape (`step_key`, `key`, `label`, `blocking`).
- `documents` : pièce courante par projet (`project_id`, `step_key`,
  `requirement_key`, `filename`, `status`, `version`).
- `document_versions` : historique des versions (ajout, retrait, validation).
- `notifications` : alertes `open`/`closed` par exigence.

## Moteur des éléments manquants

`backend/app/workflow.py` — `evaluate_project()` :

- Statuts satisfaisants : `received`, `in_analysis`, `to_validate`, `validated`,
  `conforme`.
- Si non satisfait : ouvre **une seule** alerte ouverte (aucun doublon) ;
  gravité `blocking` si l'exigence est bloquante, sinon `warning`.
- Si satisfait : ferme l'alerte ouverte et renseigne `closed_at`.
- Exécuté à chaque ajout, retrait, validation et à la lecture des manquants.

## API (protégées par RBAC)

| Route | Effet |
|-------|-------|
| `GET /api/projects/{id}/missing` | Réévalue et liste les exigences non satisfaites |
| `GET /api/projects/{id}/notifications` | Alertes ouvertes |
| `POST /api/projects/{id}/steps/{key}/documents` | Ajoute/remplace une pièce (version +1) |
| `DELETE /api/projects/{id}/documents/{doc}` | Marque la pièce `stale` (périmé) |
| `POST /api/projects/{id}/documents/{doc}/validate` | Validation humaine |

- Écriture : `can(..., "write", projet, étape)` ; le technicien sans droit sur
  l'étape appel d'offres reçoit **403**.

## Preuves (tests)

- Pièce manquante → alerte ouverte `blocking`.
- Ajout d'une pièce → alertes fermées, l'élément disparaît des manquants.
- Retrait d'une pièce → nouvel avertissement ouvert.
- Deux évaluations successives ne créent pas de doublon.
- Ré-ajout après retrait → `version = 2`.
- Validation → statut `validated`.
- Écriture interdite (technicien, appel d'offres) → **403**.
- Écriture autorisée (technicien, topographie avec tâche) → **201**.

## Interface

- Cloche de notifications dans l'en-tête (`data-testid="notifications-bell"`),
  alimentée par `GET /api/projects/{id}/notifications` avec le cookie de session.
  Compteur, panneau des éléments manquants, état vide ; silencieuse si le backend
  est indisponible.

## Ce qui reste à faire

- Envoi réel de fichiers (empreinte, stockage S3/local, aperçu, versions
  physiques) — aujourd'hui la pièce est enregistrée par métadonnées.
- Propagation « fichier modifié → livrables dépendants périmés » et réévaluation
  planifiée quotidienne.
- Canaux e-mail, escalade au chef de projet/CEO après délai.
- Page « Manquants » filtrable et analyse documentaire (OCR/RAG) côté serveur.
