# CIVEX v2 — Phase 1 : authentification et droits (rapport)

Branche : `phase-0-reconstruction` — Date : 2026-12-10

Objectif : base, authentification, contrôle d'accès serveur. Critère
d'acceptation : « Tests d'accès interdit réussis pour les 5 rôles ».

## Résultats des commandes

| Commande | Résultat |
|----------|----------|
| `python -m pytest -q` | **69 passed** (51 + 18 nouveaux) |
| `python -m backend.app.seed` | Base `civex` + 9 tables + comptes créés |
| Authentification / RBAC | 18 tests dédiés (voir `tests/test_auth_rbac.py`) |
| `npx tsc --noEmit` / `npm run lint` | **0 erreur / 0 warning** |
| `npm run test:e2e` | **16 passed** (dont 3 tests de connexion serveur) |
| Smoke live (base `civex`) | CEO 200 ; technicien 403 sur appel d'offres, 200 sur topographie ; sans session 401 |

## Base de données

- PostgreSQL 18 local via SQLAlchemy 2.0 (`backend/app/db.py`), URL configurable
  par `CIVEX_DATABASE_URL` (défaut `postgresql+psycopg2://postgres@127.0.0.1:5432/civex`).
- Tables phase 1 (`backend/app/models.py`) : `users`, `teams`, `projects`,
  `project_members`, `steps`, `tasks`, `task_dependencies`, `sessions`, `audit_log`.
- Tests isolés sur une base dédiée `civex_test` (jamais la base de dev).

## Authentification

- Mots de passe hachés **Argon2id** (`backend/app/security.py`).
- Session serveur : jeton aléatoire, stocké haché en base, cookie **HttpOnly**
  `SameSite=Lax`, expiration 8 h (`backend/app/routes_auth.py`).
- Endpoints : `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me`.
- Message d'erreur identique pour email inconnu et mot de passe erroné (pas
  d'énumération de comptes).

## Contrôle d'accès

- Matrice validée du cahier §6 dans `backend/app/rbac.py` (`MATRIX`).
- **Une seule fonction** `can(db, user, action, project_id, step_key)`.
- Règles appliquées :
  - CEO : tous les projets, toutes les étapes.
  - Autres rôles : limités aux projets où ils sont `project_members`.
  - Permission issue de la matrice (`M`/`L`/absent).
  - Écriture : `M` requis ; le chef de projet agit sur ses projets ; les autres
    rôles doivent avoir une tâche assignée dans l'étape.
- Application : `deps.enforce()` lève `403 "Accès refusé"` sans détail.
- Endpoints protégés : `/api/projects`, `/api/projects/{id}/steps`,
  `/api/projects/{id}/steps/{key}`, `/api/projects/{id}/tasks`,
  `POST /api/projects/{id}/steps/{key}/tasks`.

## Preuves (tests)

- Non authentifié → **401**.
- Cookie de session présent et **HttpOnly**.
- Logout invalide la session (`/me` → 401).
- Accès autorisé pour les 5 rôles sur une étape de leur périmètre → **200**.
- Accès interdit (matrice) : ingénieur/technicien → appel d'offres, technique
  → estimation, marchés → topographie/tracé → **403**.
- Chef de projet hors périmètre (projet non membre) → **403**.
- CEO voit tous les projets.
- Écriture : technicien avec tâche assignée → **201** ; ingénieur sur étape
  interdite → **403**.

## Comptes de démonstration (locaux)

| Rôle | Email | Mot de passe |
|------|-------|--------------|
| CEO | ceo@civex.ma | CeoPass123! |
| Chef de projet | cdp@civex.ma | CdpPass123! |
| Ingénieur | ingenieur@civex.ma | IngPass123! |
| Technicien | technicien@civex.ma | TechPass123! |
| Marchés | marches@civex.ma | MarchePass123! |

> Démonstration locale uniquement : changer ces mots de passe et désactiver le
> seed en production.

## Frontend branché sur le serveur

- `web/lib/auth-context.tsx` : `GET /api/auth/me`, `POST /api/auth/login`,
  `POST /api/auth/logout`, tous avec `credentials: "include"`.
- Plus aucun `btp_user` en `sessionStorage` : l'état client est dérivé du
  cookie HttpOnly côté serveur.
- `AuthGuard` redirige vers `/login` tant que `/me` ne renvoie pas 200.
- Tests : `web/tests/auth.spec.ts` (accès non authentifié → `/login`,
  connexion réussie → `/dashboard`, identifiants refusés → message).

## Ce qui reste à faire (phases suivantes)

- Règle de visibilité par tâche/dépendance (lecture seule si la tâche dépend
  d'une étape) — aujourd'hui : matrice + appartenance + écriture par tâche.
- Cookie `Secure` derrière HTTPS ; PostGIS et pgvector (géométrie/RAG).
- Rotation/expiration des sessions et journalisation d'audit étendue aux
  refus d'accès.
- Câbler les pages métier (workflow, documents, notifications) sur les
  endpoints protégés plutôt que sur les données locales.
