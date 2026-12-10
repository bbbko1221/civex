# Plan de migration Next.js — CIVEX v2

État : **proposé, non exécuté**. Aucune montée de version majeure n'a été appliquée.

## 1. Constat (npm audit)

- Avant `npm audit fix` : **21** vulnérabilités (2 critiques, 8 hautes, 11 modérées).
- Après `npm audit fix` (correctifs sûrs uniquement) : **11** (1 critique, 5 hautes, 5 modérées).
- Restant, non corrigeable sans montée majeure :
  - `next` (critique + hautes) : RCE dans l'optimisation d'images avec SVG, DoS
    via Server Actions, injection de réponse inter-clients en auto-hébergement.
  - `postcss` embarqué par `next` (hautes) : XSS via `</style>`, lecture
    arbitraire de fichiers `.map` via `sourceMappingURL`.
  - `eslint-config-next`, `glob`, `minimatch`, `@next/eslint-plugin-next` (hautes/modérées) :
    corrigés par `eslint-config-next` 16.
- Versions actuelles : `next 14.2.35`, `react 18.2`, `eslint 8`, `typescript 5.4`.
- `npm audit` recommande `next@16.5.1` (montée majeure).

## 2. Stratégie recommandée : 14 → 15 → 16

Une montée directe 14 → 16 cumule deux jeux de ruptures. On passe par la
dernière 15.x (LTS) d'abord.

### Étape A — Next 14.x : dernier correctif de sécurité
1. Vérifier la dernière 14.2.x publiée (patch de sécurité).
2. `npm ci`, `npm run build`, `npm run lint`, `npx tsc --noEmit`, Playwright.
3. Commit dédié, sans autre changement.

### Étape B — Next 15 (LTS)
1. `npm i next@15 react@19 react-dom@19` + `@types/react@19`.
2. Points de rupture à traiter :
   - `cookies()`, `headers()`, `params`, `searchParams` deviennent asynchrones.
   - Mise en cache des requêtes `fetch` désactivée par défaut.
   - `next lint` déprécié → migrer vers ESLint CLI.
3. Fichiers à auditer : `web/app/**` (params de `[slug]`), `web/next.config.js`.
4. Validation complète (build, lint, tsc, Playwright).

### Étape C — Next 16
1. `npm i next@16@latest`.
2. Vérifier les changements Turbopack par défaut et la configuration webpack
   personnalisée de `next.config.js` (copie Cesium via `fs.cpSync`).
3. Revalider la carte Cesium, les routes dynamiques et l'export statique.

## 3. Contrôles de sécurité à conserver

- Ne jamais exposer de secret dans `NEXT_PUBLIC_*` (le jeton Cesium reste un
  choix assumé, restreint par domaine et révoqué en cas de fuite).
- `images.remotePatterns` limité aux domaines réellement utilisés.
- L'endpoint d'optimisation d'images est le vecteur de la CVE SVG : vérifier
  qu'il n'est pas exposé à des SVG non fiables avant la montée.

## 4. Procédure de validation (à chaque étape)

```bash
cd web
npm ci
npm run lint
npx tsc --noEmit
npm run build
npm run test:e2e
```

Retour arrière : `git checkout -- package.json package-lock.json` puis `npm ci`.

## 5. Décision attendue

La migration majeure change le framework de base. Elle doit être validée
explicitement avant exécution (impact sur la dynamique d'import Cesium, sur
React 19 et sur le calendrier). En attendant, les correctifs sûrs sont
appliqués et le périmètre local (127.0.0.1) limite l'exposition.
