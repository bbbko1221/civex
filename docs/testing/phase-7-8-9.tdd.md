# CIVEX v2 — Phases 7, 8 et 9 (rapport)

Branche : `phase-0-reconstruction` — Date : 2026-12-10

## Résultats globaux

| Commande | Résultat |
|----------|----------|
| `python -m pytest -q` | **102 passed** |
| `npx tsc --noEmit` | **0 erreur** |
| `npm run lint` | **0 erreur / 0 warning** |
| `npm run build` | **Compiled successfully** |
| `npm run test:e2e` | **26 passed** |
| `python tools/backup_db.py` | Sauvegarde PostgreSQL créée |

## Phase 7 — MCP RDM7 (contrat)

`backend/app/rdm7.py`, `backend/app/routes_rdm7.py` :

- `POST /api/rdm7/validate` : valide un modèle (nœuds, barres, appuis, charges),
  vérifie les références, renvoie le nombre de degrés de liberté.
- `POST /api/rdm7/por` : génère un fichier `.POR` **provisoire** (avertissement
  explicite : à confronter au `.POR` de la version installée).
- `GET /api/rdm7/status` : détecte `RDM7_EXE`.
- `POST /api/rdm7/run` : **503 « RDM7 non installé »** quand le logiciel est
  absent ; **501** si présent mais automatisation GUI non activée. Aucun
  résultat simulé. Rôle technicien → **403**.
- 6 tests : validation, rejet de nœud inconnu, génération `.POR`, indisponibilité,
  refus de rôle.

**Limite honnête** : le cahier exige une exploration réelle de la fenêtre RDM7
(pywinauto, `.POR` de référence) et trois cas vérifiés à la main. Sans le
logiciel Windows dans cet environnement, cette validation n'est pas réalisable
et n'est pas revendiquée.

## Phase 8 — CNER

`backend/app/routes_cner.py`, `web/app/(app)/cner/page.tsx` :

- `GET /api/cner/resources` : liens du portail CNER, avec la mention « pas d'API
  publique » ; les sous-applications passent par le portail authentifié.
- `POST /api/cner/traffic/import` : import CSV `year, road, section, tmg`,
  validation stricte (rejet des lignes invalides), mise à jour si la section
  existe, rôles autorisés (marchés exclu technicien).
- `GET /api/cner/traffic` : recueils importés.
- Page « Ressources CNER » : liens officiels, import et tableau du trafic.
- 5 tests : liens, import, ré-import (mise à jour), ligne invalide rejetée,
  technicien refusé (403) ; 1 test Playwright.

## Phase 9 — Tests, sauvegardes, déploiement

- Suite complète : **102 tests Python**, **26 tests Playwright**, `tsc`, lint et
  build verts.
- `tools/backup_db.py` : sauvegarde `pg_dump` datée dans `data/backups/`
  (dossier ignoré par Git), restauration `pg_restore` documentée.
- `docs/DEPLOYMENT.md` : installation, configuration, comptes, tests, sauvegarde,
  mise en production et limites connues.
- `setup.bat` / `run.bat` : installation et lancement en une commande.

## Éléments non réalisables ici (signalés, jamais simulés)

- **RDM7** : exécution GUI (logiciel Windows absent).
- **OCR** des PDF scannés (Tesseract non configuré) : import refusé explicitement.
- **RAG LLM** : nécessite `OPENROUTER_API_KEY` ; sinon mode extractif avec sources.
- **Évaluation 50 questions** : nécessite le corpus réel (CPS, décret 2-22-431,
  CCAG-T, CCTG) et une clé IA.
- **CNER** : aucune API publique ; import manuel des recueils.
- **PostGIS** : non utilisé (géométrie stockée en GeoJSON WGS84).

## Conclusion

Le socle CIVEX v2 couvre le cycle complet avec des garanties vérifiées :
authentification et RBAC serveur, workflow et notifications, import de tracé,
contrôle BPDE, RAG avec citations, contrat RDM7, ressources CNER, sauvegarde et
déploiement. Les dépendances externes manquantes sont explicites et renvoient
« Non disponible » plutôt que des résultats fictifs.
