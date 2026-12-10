# CIVEX v2 — Phase 0 : rapport de vérification (TDD)

Branche : `phase-0-reconstruction`
Date : 2026-12-10

## Objectif de la phase 0

Branche dédiée, installation reproductible, nettoyage, correctif Cesium et
correction des bugs listés au §2 du cahier. Critère d'acceptation : « Une
commande lance tout ; la carte s'affiche sans clic ; tests verts ».

## Preuves (commandes exécutées)

| # | Commande | Résultat |
|---|----------|----------|
| 1 | `python -m pytest -q` | **47 passed** |
| 2 | `npx tsc --noEmit` (web) | **0 erreur** |
| 3 | `npm run lint` (web) | **0 erreur, 0 warning** |
| 4 | `npm run build` (web) | **Compiled successfully**, 16 routes |
| 5 | `npm run test:e2e` (web, Playwright) | **7 passed** |

## Couverture par test

| # | Garantie | Fichier de test | Type | Résultat |
|---|----------|-----------------|------|----------|
| 1 | Le paquet `src` local n'est pas éclipsé par un `src` externe | `tests/test_imports.py` | unit | PASS |
| 2 | Une ligne supplémentaire d'une offre évalue sa propre erreur arithmétique (plus de `result` périmé) | `tests/test_math_engine.py` | unit | PASS |
| 3 | `OfferLine` accepte et vérifie `montant_propose` | `tests/test_math_engine.py` | unit | PASS |
| 4 | `/api/chat` répond « Non disponible » (503) sans fournisseur, 400 si vide, `success:false` en erreur | `tests/test_backend_api.py` | integration | PASS |
| 5 | `/api/mcp/execute` rejette toute méthode hors liste blanche (400) | `tests/test_backend_api.py` | integration | PASS |
| 6 | `/api/mcp/execute` rejette un PDF hors dossier autorisé, sans appeler le client | `tests/test_backend_api.py` | integration | PASS |
| 7 | `pdf health` fonctionne toujours | `tests/test_backend_api.py` | integration | PASS |
| 8 | La carte apparaît sans clic, aucun 404 `/cesium/`, un seul script | `web/tests/cesium-viewer.spec.ts` | E2E | PASS |
| 9 | La carte reste affichée après rechargement et changement d'onglet | `web/tests/cesium-viewer.spec.ts` | E2E | PASS |
| 10 | Changer d'outil ne recharge pas la carte (même nœud canvas) | `web/tests/cesium-viewer.spec.ts` | E2E | PASS |
| 11 | Les outils non codés (leveling, volume, dtm) sont masqués | `web/tests/cesium-viewer.spec.ts` | E2E | PASS |
| 12 | Création/suppression de projet sans code `1234` | `web/tests/projects.spec.ts` | E2E | PASS |
| 13 | L'état des actions est réinitialisé au changement d'étape | `web/tests/workflow-step.spec.ts` | E2E | PASS |

## Cycles RED → GREEN (bugs)

- `math_engine` : les deux nouveaux tests échouaient en `UnboundLocalError` /
  valeur périmée avant correctif, puis passent.
- `/api/chat` et `/api/mcp/execute` : les 4 tests échouaient (200 + `success:true`
  mensonger, `getattr` exécuté) avant la liste blanche et la suppression de
  l'import Tkinter, puis passent.

## Ce qui marche

- Installation : `setup.bat` (venv, dépendances épinglées, `npm ci`, copies
  `.env`, `pytest`) puis lancement `run.bat`. Une seule commande pour installer.
- Viewer Cesium : conteneur toujours monté, initialisation unique, loader
  partagé, une seule barre d'outils, surface en projection ENU, profil
  échantillonné sur le terrain.
- API : `/health`, `/api/projects/{id}/map-data`, `/api/chat` (honnête),
  `/api/mcp/execute` (liste blanche typée + dossiers autorisés).
- Moteur BPDE : comparaison et export Excel testés.
- Anciennes interfaces Tkinter/Streamlit archivées dans `legacy/` (non collectées).

## Ce qui est simulé ou non disponible (signalé explicitement)

- **Cesium sans jeton Ion** : état « Non disponible — jeton Cesium requis ».
  Aucun fond de repli fictif.
- **Projet de démonstration** : un seul projet, nommé « Démonstration — données
  fictives (non réelles) », aucune géométrie projet, bandeau « non réelles ».
- **Assistant IA** : sans `OPENROUTER_API_KEY`, réponse `503 Non disponible`
  (plus de fausse réussite ni de `setTimeout` imitant une analyse).
- **Auth / rôles** : toujours côté navigateur. La vraie authentification et le
  RBAC serveur sont prévus en phase 1.

## Ce qui manque (phases suivantes)

- Phase 1 : base PostgreSQL/PostGIS, authentification Argon2 + sessions, RBAC
  serveur (`can()` unique), refus 403.
- Phase 2 : design system (Sora/IBM Plex, variables CSS uniques, RTL).
- Phase 3 : exigences par étape, moteur des éléments manquants, notifications.
- Phase 4 : import LandXML/DXF/KML, My Maps, analyse du tracé.
- Phase 5 : BPDE branché sur l'étape appel d'offres.
- Phase 6 : RAG + API IA ; Phase 7 : MCP RDM7 ; Phase 8 : CNER.

## Action requise hors code

- Révoquer le jeton Cesium Ion déjà diffusé sur https://ion.cesium.com, puis
  restreindre le nouveau jeton par domaine. Aucun jeton n'est versionné.
