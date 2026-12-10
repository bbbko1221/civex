import {test, expect} from "@playwright/test";
import {seedUser} from "./helpers";

const cors = {
  "content-type": "application/json",
  "access-control-allow-origin": "http://localhost:3000",
  "access-control-allow-credentials": "true",
};

const geojson = {
  type: "FeatureCollection",
  features: [
    {
      type: "Feature",
      properties: {type: "route", name: "Tracé de test"},
      geometry: {
        type: "LineString",
        coordinates: [
          [-10.15, 29.395, 250],
          [-10.14, 29.4, 252],
          [-10.13, 29.405, 255],
        ],
      },
    },
    {
      type: "Feature",
      properties: {type: "pk_marker", label: "P1"},
      geometry: {type: "Point", coordinates: [-10.15, 29.395, 250]},
    },
  ],
};

test("les vues 2D et 3D affichent le tracé chargé", async ({page}) => {
  await seedUser(page, "ceo");
  await page.route("**/api/projects/**/map-data", async (route) => {
    await route.fulfill({
      status: 200,
      headers: cors,
      body: JSON.stringify({success: true, project: {id: 1}, geojson}),
    });
  });
  await page.route("**/api/projects/**/alignment", async (route) => {
    await route.fulfill({status: 404, headers: cors, body: "{}"});
  });

  await page.goto("/dashboard/ceo", {waitUntil: "domcontentloaded"});

  await page.getByRole("button", {name: "2D", exact: true}).click();
  const map2d = page.getByTestId("map-2d");
  await expect(map2d).toBeVisible();
  await expect(map2d).toHaveAttribute("data-routes", "1", {timeout: 20_000});
  await expect(map2d.locator(".leaflet-overlay-pane path")).not.toHaveCount(0, {timeout: 20_000});

  await page.getByRole("button", {name: "3D", exact: true}).click();
  const map3d = page.getByTestId("map-3d");
  await expect(map3d).toBeVisible();
  await expect(map3d).toHaveAttribute("data-routes", "1", {timeout: 20_000});
  await expect(map3d.locator("canvas")).toBeVisible();
});
