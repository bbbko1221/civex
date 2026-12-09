# Migration vers la stack web Next.js + FastAPI

Ce document décrit la nouvelle architecture et comment la faire fonctionner en local.

## Structure

- `web/` : frontend Next.js + TypeScript + TailwindCSS + Shadcn/ui
- `backend/` : API FastAPI + services MCP + base SQLite
- `src/` : ancienne app Tkinter (conservée en référence)

## Stack

### Frontend
- Next.js 14 + TypeScript
- TailwindCSS + Shadcn/ui
- Leaflet + React-Leaflet (carte 2D)
- Three.js + @react-three/fiber + @react-three/drei (vue 3D)
- Framer Motion (animations)
- Recharts (graphiques)
- Lucide React (icônes)

### Backend
- FastAPI
- Uvicorn
- SQLite (via `src/core/database.py`)
- Connecteurs MCP : AutoCAD, Covadis, Revit, Excel, PDF, OpenClaw

## Lancer le frontend

```bash
cd web
npm install
npm run dev
```

Le frontend sera disponible sur `http://localhost:3000`.

## Lancer le backend

```bash
cd backend
pip install -r requirements.txt
python -m app.main
```

Le backend sera disponible sur `http://localhost:8000`.

## Points d'attention

- Le frontend appelle le backend sur `http://localhost:8000`.
- CORS est ouvert pour `localhost:3000` et `localhost:3001`.
- La base SQLite est dans `data/btp.db` comme avant.

## Prochaines étapes

- Brancher les vraies données SQLite dans les composants
- Brancher les connecteurs MCP réels
- Ajouter l'authentification
- Ajouter React Flow pour l'orchestrateur
