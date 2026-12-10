import {test, expect} from "@playwright/test";
import {openCesium, seedUser} from "./helpers";

const stubGeoJson = {
  success: true,
  project: {id: 1},
  geojson: {
    type: "FeatureCollection",
    features: [
      {
        type: "Feature",
        properties: {type: "route"},
        geometry: {
          type: "LineString",
          coordinates: [
            [-10.14, 29.4, 250],
            [-10.135, 29.405, 252],
            [-10.13, 29.41, 255],
          ],
        },
      },
      {
        type: "Feature",
        properties: {type: "pk_marker", label: "P1"},
        geometry: {type: "Point", coordinates: [-10.14, 29.4, 250]},
      },
    ],
  },
};

test.describe("Cesium — liaison projet de démonstration", () => {
  test.beforeEach(async ({page}) => {
    await seedUser(page, "ceo");
  });

  test("le projet de démonstration charge /api/projects/1/map-data et l'étiquette", async ({page}) => {
    const calls: string[] = [];
    await page.route("**/api/projects/**/map-data", async (route) => {
      calls.push(route.request().url());
      await route.fulfill({status: 200, contentType: "application/json", body: JSON.stringify(stubGeoJson)});
    });

    await openCesium(page);

    await expect.poll(() => calls.length, {timeout: 20_000}).toBeGreaterThan(0);
    expect(calls.some((url) => url.includes("/api/projects/1/map-data"))).toBe(true);
    await expect(page.getByTestId("demo-data-notice")).toBeVisible();
  });
});

test.describe("Cesium — projet utilisateur sans données", () => {
  test.beforeEach(async ({page}) => {
    await seedUser(page, "ceo");
    await page.addInitScript(() => {
      const project = {
        metadata: {
          id: "proj_999",
          nom: "Projet local utilisateur",
          reference: "",
          maitre_ouvrage: "",
          lieu: "",
          dateCreation: "2026-01-01",
          dateDebut: "",
          dateFinPrevue: "",
          statut: "draft",
          avancement: 0,
        },
        workflow: {},
        fichiers: [],
        plans: [],
        budget: {budgetPrevu: 0, budgetRealise: 0, depenses: [], margePrevue: 0},
        notifications: [],
      };
      sessionStorage.setItem("btp_local_projects_v2", JSON.stringify([project]));
      sessionStorage.setItem("btp_local_current_project_id_v2", "proj_999");
    });
  });

  test("affiche 'aucune donnée' sans mention démonstration et n'appelle pas l'API", async ({page}) => {
    const calls: string[] = [];
    await page.route("**/api/projects/**/map-data", async (route) => {
      calls.push(route.request().url());
      await route.fulfill({status: 200, contentType: "application/json", body: JSON.stringify(stubGeoJson)});
    });

    await openCesium(page);

    await expect(page.getByTestId("no-project-data")).toBeVisible({timeout: 20_000});
    await expect(page.getByTestId("demo-data-notice")).toHaveCount(0);
    expect(calls.length).toBe(0);
  });
});
