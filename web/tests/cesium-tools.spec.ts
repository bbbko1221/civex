import {test, expect, type Page, type Locator} from "@playwright/test";
import {openCesium, seedUser} from "./helpers";

async function clickCanvas(canvas: Locator, fx: number, fy: number) {
  const box = await canvas.boundingBox();
  if (!box) throw new Error("Canvas sans dimensions");
  const page = canvas.page();
  await page.mouse.click(box.x + box.width * fx, box.y + box.height * fy);
  // Espacement : deux clics trop rapprochés sont pris pour un double-clic (zoom Cesium).
  await page.waitForTimeout(400);
}

async function selectTool(page: Page, tool: string) {
  await page.getByTestId(`tool-btn-${tool}`).click();
  // Attendre que l'outil soit réellement actif avant de cliquer sur la carte.
  await expect(page.getByTestId("cesium-root")).toHaveAttribute("data-active-tool", tool);
}

/** Stub déterministe du MNT pour les profils (aucune dépendance réseau). */
async function stubTerrain(page: Page) {
  await page.evaluate(() => {
    const Cesium = (window as unknown as {Cesium: any}).Cesium;
    Cesium.sampleTerrainMostDetailed = async (_provider: any, samples: any[]) =>
      samples.map((sample: any, index: number) => ({
        longitude: sample.longitude,
        latitude: sample.latitude,
        height: 200 + index * 0.2,
      }));
  });
}

test.describe("Cesium — outils cliqués sur la carte", () => {
  test.beforeEach(async ({page}) => {
    await seedUser(page, "ceo");
  });

  test("Mesurer : deux clics produisent une distance", async ({page}) => {
    await openCesium(page);
    const canvas = page.locator('[data-testid="cesium-container"] canvas');
    await expect(canvas).toBeVisible({timeout: 30_000});

    await selectTool(page, "measure");
    await clickCanvas(canvas, 0.45, 0.45);
    await clickCanvas(canvas, 0.6, 0.55);

    const result = page.getByTestId("cesium-measure-result");
    await expect(result).toBeVisible({timeout: 10_000});
    await expect(result).toContainText("Distance totale");
    const text = await result.textContent();
    const value = Number((text || "").replace(/[^0-9.]/g, ""));
    expect(value).toBeGreaterThan(0);
  });

  test("Surface : trois clics produisent une surface, Effacer la retire", async ({page}) => {
    await openCesium(page);
    const canvas = page.locator('[data-testid="cesium-container"] canvas');
    await expect(canvas).toBeVisible({timeout: 30_000});

    await selectTool(page, "area");
    await clickCanvas(canvas, 0.45, 0.45);
    await clickCanvas(canvas, 0.6, 0.55);
    await clickCanvas(canvas, 0.5, 0.5);

    const result = page.getByTestId("cesium-area-result");
    await expect(result).toBeVisible({timeout: 10_000});
    await expect(result).toContainText("Surface");

    await page.getByTestId("tool-clear").click();
    await expect(page.getByTestId("cesium-area-result")).toHaveCount(0);
  });

  test("Profil : deux clics produisent un profil (terrain simulé)", async ({page}) => {
    await openCesium(page);
    const canvas = page.locator('[data-testid="cesium-container"] canvas');
    await expect(canvas).toBeVisible({timeout: 30_000});

    await stubTerrain(page);
    await selectTool(page, "profile");
    await clickCanvas(canvas, 0.45, 0.45);
    await clickCanvas(canvas, 0.6, 0.55);

    const profile = page.getByTestId("cesium-profile");
    await expect(profile).toBeVisible({timeout: 15_000});
    await expect(profile).toContainText("points");
  });

  test("Coupe altimétrique : deux clics produisent une coupe (terrain simulé)", async ({page}) => {
    await openCesium(page);
    const canvas = page.locator('[data-testid="cesium-container"] canvas');
    await expect(canvas).toBeVisible({timeout: 30_000});

    await stubTerrain(page);
    await selectTool(page, "altitude");
    await clickCanvas(canvas, 0.45, 0.45);
    await clickCanvas(canvas, 0.6, 0.55);

    const cut = page.getByTestId("cesium-altitude-cut");
    await expect(cut).toBeVisible({timeout: 15_000});
    await expect(cut).toContainText("points");
  });
});
