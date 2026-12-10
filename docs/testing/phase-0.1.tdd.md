# CIVEX v2 — Phase 0.1 : rapport de vérification

Branche : `phase-0-reconstruction` — Date : 2026-12-10

Corrections demandées après revue : tracé, profil sans interpolation, surface
remplacée, tests réels de carte, `npm audit`, écoute backend. Méthode : test
d'abord (RED), puis correctif (GREEN).

## Résultats des commandes

| Commande | Résultat |
|----------|----------|
| `python -m pytest -q` | **51 passed** |
| `npx tsc --noEmit` (web) | **0 erreur** |
| `npm run lint` (web) | **0 erreur, 0 warning** |
| `npm run build` (web) | **Compiled successfully** |
| `npm run test:e2e` (web, avec jeton Cesium) | **13 passed** |
| `npx playwright test tests/cesium-*.spec.ts` (sans jeton) | **10 skipped** (aucun échec) |
| `npm audit` | 21 → **11** vulnérabilités (correctifs sûrs appliqués) |

## 1. Tracé du projet

- Le projet de démonstration porte désormais `isDemo: true` et
  `sourceProjectId: 1` (`web/lib/projects.ts`, `project-provider.tsx`).
- Les 4 tableaux de bord passent `projectId={sourceProjectId ?? id}` et
  `isDemo` au viewer.
- Un projet créé par l'utilisateur (identifiant `proj_<date>`) n'est **pas**
  marqué démonstration : il affiche « Aucune donnée cartographique… » et
  n'appelle pas l'API.
- Tests : `web/tests/cesium-project-mapping.spec.ts`
  - démonstration → requête `/api/projects/1/map-data` + étiquette visible ;
  - projet utilisateur → bandeau « aucune donnée », pas de mention démo, zéro requête.

## 2. Profil et coupe

- `samplePolyline` suit **tous** les segments cliqués (tous les points, pas
  seulement le premier et le dernier).
- Si le terrain est indisponible, retour `null` et affichage
  « Profil : Non disponible — terrain requis » (`cesium-profile-unavailable`,
  idem coupe). Plus aucune interpolation linéaire présentée comme un profil.
- Tests : `web/tests/cesium-tools.spec.ts` (Profil, Coupe) avec MNT simulé
  déterministe.

## 3. Surface

- Le polygone et l'étiquette sont **remplacés** à chaque point (plus
  d'empilement) via `removeEntities` sur le groupe de l'outil.
- Bouton **« Effacer »** (`data-testid="tool-clear"`) : retire tous les dessins
  et réinitialise les valeurs.
- Bug de fond corrigé : `Cesium.Matrix4.inverseTransformation` exige un
  paramètre `result` dans Cesium 1.144 ; sans lui, la surface lançait
  `TypeError: Cannot set properties of undefined`. `web/lib/cesium-geometry.ts`
  passe désormais `new Cesium.Matrix4()` / `new Cesium.Cartesian3()`.
- Test : Surface (3 clics → valeur > 0, puis Effacer → disparition).

## 4. Tests de carte

- Les specs cliquent sur le canevas et vérifient la valeur de chaque outil
  (Mesurer, Surface, Profil, Coupe).
- Gestionnaire de clic unique lisant l'outil via une ref : plus de course au
  changement d'outil. Repli `camera.pickEllipsoid` si `pickPosition` est indisponible.
- **Sans jeton Cesium** : 10 tests sont `skipped` (vérifié en retirant
  temporairement `.env.local`), jamais en échec.

## 5. npm audit

- Correctifs sûrs appliqués (`npm audit fix`) : 21 → 11 vulnérabilités.
- Reste non corrigeable sans montée majeure : `next` (RCE image SVG, DoS Server
  Actions, injection de réponse), `postcss` embarqué, `eslint-config-next`.
- Plan de migration Next 14 → 15 → 16 proposé, **non exécuté** :
  `docs/security/nextjs-migration-plan.md`.

## 6. Backend

- Écoute sur **127.0.0.1** uniquement (plus `0.0.0.0`).
- Plus aucune fuite `str(exc)` : erreurs internes journalisées côté serveur,
  réponse générique « Erreur interne du service » (500) ; validation générique
  « Paramètres invalides » (400).
- Tests : `test_mcp_validation_error_is_generic`,
  `test_mcp_internal_error_is_not_leaked`, `test_chat_internal_error_is_not_leaked`,
  `test_backend_binds_loopback_only`.

## Éléments à décider / hors périmètre

- **Matrice des rôles (cahier §6)** : à confirmer par l'encadrant avant la phase 1.
- **Jeton Cesium** : l'ancien jeton diffusé doit être révoqué sur ion.cesium.com
  (action côté compte ; aucun jeton n'est versionné).
- Authentification/RBAC serveur : phase 1.
