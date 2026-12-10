# CIVEX v2 — Phase 2 : design system et écrans (rapport)

Branche : `phase-0-reconstruction` — Date : 2026-12-10

Objectif : design system et écrans. Critère d'acceptation : « Parcours complet
en clair, sombre, français, arabe ».

## Résultats des commandes

| Commande | Résultat |
|----------|----------|
| `python -m pytest -q` | **69 passed** |
| `npx tsc --noEmit` | **0 erreur** |
| `npm run lint` | **0 erreur / 0 warning** |
| `npm run build` | **Compiled successfully** |
| `npm run test:e2e` | **21 passed** (dont 5 tests thème/langue) |

## Couleurs — source unique

- Palette du cahier §5 codée en variables CSS `R G B` dans `web/app/globals.css`
  (`:root` = sombre, `.light` = clair) : fond, panneau, texte, action/relevé
  topo, attention, conforme, bloquant.
- `web/tailwind.config.js` mappe toutes les couleurs sur
  `rgb(var(--token) / <alpha-value>)` : une seule source, opacités Tailwind
  (`bg-primary/10`) conservées.
- Contraste visé AA (texte clair sur panneau sombre, texte foncé sur fond clair).

## Typographie et formes

- Sora (titres), IBM Plex Sans (texte), IBM Plex Sans Arabic (arabe), chargées
  via le layout racine ; repli système si hors ligne.
- Chiffres tabulaires (`.tabular`).
- Coins : 16 px panneaux (`rounded-lg`), 10 px contrôles (`rounded-md`).

## Thème et internationalisation

- `ThemeApplicator` applique `dark`/`light`, `data-theme`, `lang` et `dir`.
- Script inline avant le premier rendu : pas de clignotement, thème et langue
  restaurés depuis `localStorage`.
- Traductions fr / ar / en pour le shell (navigation, catégories, 10 étapes,
  barre d'état, actions) dans `web/lib/i18n.ts`.
- **Arabe : `dir="rtl"`** et police arabe appliqués à tout le document.
- Sélecteur de thème et de langue dans l'en-tête (`data-testid="theme-toggle"`,
  `"language-select"`).
- Mouvement réduit respecté (`prefers-reduced-motion`).

## Convivialité

- Emojis remplacés par des icônes **Lucide** (barre d'outils Cesium, états vides).
- **Plus d'`alert()` ni de `prompt()`** :
  - OpenClaw : aide en ligne ;
  - documents : messages de statut inline ;
  - annotation carte : formulaire React dédié (`data-testid="annotation-dialog"`).

## Preuves (tests)

- Thème sombre par défaut (`html.dark`, `data-theme=dark`).
- Bascule clair puis persistance après rechargement.
- Arabe : `dir="rtl"`, `lang="ar"`, libellé « لوحة القيادة » visible, persistant.
- Anglais → français : direction et libellés.
- OpenClaw : aide en ligne affichée, aucun dialogue natif déclenché.

## Ce qui reste à faire

- Palette de commandes (Ctrl+K) et centre de notifications.
- Traduction du **contenu** des pages métier (les tableaux de bord restent en
  français ; seule la coque est traduite).
- Visite guidée au premier accès, adaptation tablette dédiée.
- Séquence de mouvement « le tracé se dessine à l'import » (phase 4, import).
