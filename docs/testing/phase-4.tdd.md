# CIVEX v2 — Phase 4 : import et analyse du tracé, My Maps

Branche : `phase-0-reconstruction` — Date : 2026-12-10

Objectif : importer un tracé (LandXML, DXF, KML…) avec un système de
coordonnées fiable, l'analyser et mettre la carte à jour. Critère
d'acceptation : « Un LandXML, un DXF et un KML réels au bon endroit ; tableau
de bord à jour. »

## Résultats des commandes

| Commande | Résultat |
|----------|----------|
| `python -m pytest -q` | **83 passed** (77 + 6 nouveaux) |
| `npx tsc --noEmit` | **0 erreur** |
| `npm run lint` | **0 erreur / 0 warning** |
| `npm run build` | **Compiled successfully** |
| `npm run test:e2e` | **23 passed** (dont 1 test d'import) |

## Formats et système de coordonnées

`backend/app/geo/importers.py` :

- **LandXML** : géométrie `Line`/`Pnt`, EPSG lu dans `CoordinateSystem`
  (ordre northing/easting inversé avant projection).
- **DXF** : `LINE`, `LWPOLYLINE`, `POLYLINE` via `ezdxf` ; **CRS obligatoire**.
- **KML / KMZ** : `LineString` / `gx:Track`, WGS84 par spécification.
- **GeoJSON**, **GPX**, **CSV/TXT** (colonnes X/Y/Z détectées).
- **Le CRS n'est jamais deviné** : fichier ou fourni par l'appelant, sinon
  **400 « Système de coordonnées requis »**. Alias Merchich Lambert
  (26191/26192/26194/26195) et WGS84 reconnus.
- Projection en WGS84 avec **pyproj** (`always_xy=True`).

## Analyse

- Longueur (haversine), nombre de points, emprise (bbox), présence d'altitude.
- Contrôle géométrique : au moins deux points, coordonnées dans les bornes ;
  sinon message explicite.
- Résultat stocké en `alignments` (GeoJSON WGS84, version, format, CRS auteur).
- L'import renvoie `stale_steps = [cubatures_metres, estimation_devis]`.

## API

| Route | Effet |
|-------|-------|
| `POST /api/projects/{id}/alignments/import` | Import multipart + analyse, version +1 |
| `GET /api/projects/{id}/alignment` | Dernier tracé (GeoJSON + analyse) |
| `GET /api/projects/{id}/alignments` | Historique des versions |
| `GET /api/projects/{id}/alignment/export.kml` | Export KML pour My Maps |

- Écriture protégée par `can(write, projet, "trace_en_plan")` ; le service des
  marchés reçoit **403**.

## Interface

- Composant « Importer le tracé » sur l'étape **Tracé en plan** : fichier,
  choix du CRS, import, affichage de l'analyse (format, points, longueur, CRS).
- Bouton **« Exporter pour My Maps »** (téléchargement KML).
- La carte Cesium charge le dernier tracé importé et se rafraîchit après import
  (événement `alignment-updated`).

## Preuves (tests)

- KML importé → format, 3 points, longueur > 0, GeoJSON `LineString`.
- LandXML → EPSG:26191 lu dans le fichier, longueur cohérente.
- DXF sans CRS → **400** ; avec CRS → **201**.
- Deux imports → versions 1 puis 2 ; `GET /alignment` renvoie la version 2.
- Export KML après import → `LineString` et `coordinates` présents.
- Rôle marchés → **403**.

## Ce qui reste à faire

- Stockage physique des fichiers et empreintes ; conversion DWG vers DXF.
- Contrôles géométriques avancés (alignements, rayons, courbes) et profil en
  long issu du tracé.
- Shapefile/GeoPandas, comparaison avec la version précédente.
- Propagation persistée des étapes « périmées » (aujourd'hui renvoyée dans la
  réponse) et réévaluation planifiée.
