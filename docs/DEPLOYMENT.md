# CIVEX v2 — Installation et déploiement

## Prérequis

- Python 3.11+
- Node.js 18+ (npm)
- PostgreSQL 14+ en service local

## Lanceur

Double-cliquer **`Lancer_CIVEX.bat`** : il installe si nécessaire, puis démarre
l'API et le frontend et ouvre `http://127.0.0.1:3000`.

## Installation en une commande

```bat
setup.bat
```

Le script : vérifie les prérequis, crée `.venv`, installe `requirements.txt`,
installe le frontend (`npm ci`), copie `config/.env.example` et
`web/.env.local.example`, initialise la base (tables, comptes, exigences),
lance `pytest`, puis démarre l'application.

## Lancement

```bat
run.bat
```

- Frontend : http://127.0.0.1:3000
- API : http://127.0.0.1:8000 (documentation : `/docs`)
- Le backend écoute uniquement sur **127.0.0.1** ; l'application et l'API
  partagent le même hôte pour que le cookie de session soit envoyé.

## Configuration

- `config/.env` : LLM (`OPENROUTER_API_KEY`), chemins, OCR.
- `web/.env.local` : `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`, jeton Cesium Ion.
- Base : `CIVEX_DATABASE_URL` (défaut
  `postgresql+psycopg2://postgres@127.0.0.1:5432/civex`).

> Ne jamais versionner `config/.env` ni `web/.env.local`. Le jeton Cesium est
> visible côté navigateur : le restreindre par domaine et le révoquer sur
> https://ion.cesium.com en cas de fuite.

## Comptes de démonstration (locaux)

`ceo@civex.ma / CeoPass123!`, `cdp@civex.ma / CdpPass123!`,
`ingenieur@civex.ma / IngPass123!`, `technicien@civex.ma / TechPass123!`,
`marches@civex.ma / MarchePass123!`.
Changer ces mots de passe avant tout usage réel.

## Tests

```bat
python -m pytest -q
cd web
npx tsc --noEmit
npm run lint
npm run build
npm run test:e2e
```

## Sauvegarde et restauration

```bat
python tools/backup_db.py
```

Écrit `data/backups/civex_<date>.dump` (format custom). Restauration :

```bat
pg_restore -h 127.0.0.1 -U postgres -d civex -c data/backups/civex_<date>.dump
```

Planifier la sauvegarde (ex. quotidienne) via le Planificateur de tâches Windows.

## Mise en production — points de vigilance

- Passer le cookie de session en `Secure` derrière HTTPS.
- Restreindre `allow_origins` du CORS au domaine réel.
- Changer les comptes de démonstration et désactiver le seed.
- Appliquer le plan de migration Next.js (`docs/security/nextjs-migration-plan.md`).
- Restreindre/renouveler le jeton Cesium ; le proxy serveur est recommandé.

## Limites connues (signalées, non simulées)

- **RDM7** : l'exécution réelle nécessite le logiciel Windows (non présent).
  L'API valide le modèle et génère un `.POR` provisoire ; `run` renvoie
  « Non disponible ».
- **OCR** : les PDF scannés sont refusés (« OCR requis »).
- **RAG** : recherche mots-clés ; sans clé LLM, réponse extractive avec sources.
- **CNER** : pas d'API publique ; liens vers le portail et import manuel des
  recueils de trafic.
