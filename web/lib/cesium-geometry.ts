/**
 * Calcul de surface au sol à partir de points Cesium (Cartesian3).
 *
 * Le calcul historique multipliait des degrés de longitude et de latitude par
 * des constantes de mètres, ce qui oubliait le facteur cos(latitude) : à 29.4°
 * il surestimait la surface d'environ 14.8 %. On projette désormais chaque
 * point dans le repère local ENU (Est-Nord-Haut) centré sur le centroïde du
 * polygone, puis on applique la formule du lacet (shoelace) sur x*y.
 *
 * Aucune donnée synthétique n'est produite ici : seules les coordonnées
 * réellement fournies sont projetées.
 */
export type CartesianLike = {x: number; y: number; z: number};

type CesiumLike = {
  Cartesian3: {
    fromDegrees: (longitude: number, latitude: number, height?: number) => CartesianLike;
    new (x?: number, y?: number, z?: number): CartesianLike;
  };
  Cartographic: {
    fromCartesian: (cartesian: CartesianLike) => {longitude: number; latitude: number; height: number};
  };
  Transforms: {
    eastNorthUpToFixedFrame: (origin: CartesianLike) => any;
  };
  Matrix4: {
    new (): any;
    // Depuis Cesium 1.144 le paramètre `result` est obligatoire.
    inverseTransformation: (matrix: any, result: any) => any;
    multiplyByPoint: (matrix: any, point: CartesianLike, result: CartesianLike) => CartesianLike;
  };
};

/** Surface (m²) d'un polygone de Cartesian3, projeté en plan local ENU. */
export function computePolygonAreaM2(Cesium: CesiumLike, positions: CartesianLike[]): number {
  if (!positions || positions.length < 3) return 0;

  const cartographics = positions.map((position) => Cesium.Cartographic.fromCartesian(position));
  const centroidLon = cartographics.reduce((sum, c) => sum + c.longitude, 0) / cartographics.length;
  const centroidLat = cartographics.reduce((sum, c) => sum + c.latitude, 0) / cartographics.length;

  // Origine du repère local : le centroïde, ramené à l'ellipsoïde (h = 0).
  const origin = Cesium.Cartesian3.fromDegrees(centroidLon, centroidLat, 0);
  const enuToFixed = Cesium.Transforms.eastNorthUpToFixedFrame(origin);
  // `result` est obligatoire dans Cesium 1.144 (sinon TypeError à l'exécution).
  const fixedToEnu = Cesium.Matrix4.inverseTransformation(enuToFixed, new Cesium.Matrix4());

  const local = cartographics.map((c) =>
    Cesium.Matrix4.multiplyByPoint(
      fixedToEnu,
      Cesium.Cartesian3.fromDegrees(c.longitude, c.latitude, 0),
      new Cesium.Cartesian3(),
    ),
  );

  let doubleArea = 0;
  for (let i = 0; i < local.length; i++) {
    const current = local[i];
    const next = local[(i + 1) % local.length];
    doubleArea += current.x * next.y - next.x * current.y;
  }
  return Math.abs(doubleArea) / 2;
}
