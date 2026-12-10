import {test, expect} from "@playwright/test";
import {openCesium, seedUser} from "./helpers";

test.describe("Viewer Cesium", () => {
  test.beforeEach(async ({page}) => {
    await seedUser(page, "ceo");
  });

  test("affiche le canevas sans clic, sans 404 Cesium, un seul script", async ({page}) => {
    const missing: string[] = [];
    page.on("response", (response) => {
      if (response.status() === 404 && response.url().includes("/cesium/")) {
        missing.push(response.url());
      }
    });

    await openCesium(page);

    const canvas = page.locator('[data-testid="cesium-container"] canvas');
    await expect(canvas).toBeVisible({timeout: 30_000});
    await expect(page.getByTestId("cesium-loading")).toBeHidden();
    await expect(page.getByTestId("cesium-error")).toHaveCount(0);
    expect(missing).toEqual([]);
    expect(await page.locator('script[src="/cesium/Cesium.js"]').count()).toBe(1);
  });

  test("reste affiche apres rechargement et changement d'onglet", async ({page}) => {
    await openCesium(page);
    const canvas = page.locator('[data-testid="cesium-container"] canvas');
    await expect(canvas).toBeVisible({timeout: 30_000});

    await page.reload();
    await page.getByRole("button", {name: "Cesium", exact: true}).click();
    await expect(canvas).toBeVisible({timeout: 30_000});

    await page.getByRole("link", {name: "Mes projets"}).click();
    await page.getByRole("link", {name: "Tableau de bord"}).click();
    await page.getByRole("button", {name: "Cesium", exact: true}).click();
    await expect(canvas).toBeVisible({timeout: 30_000});

    expect(await page.locator('script[src="/cesium/Cesium.js"]').count()).toBe(1);
  });

  test("changer d'outil ne recharge pas la carte", async ({page}) => {
    await openCesium(page);
    const canvas = page.locator('[data-testid="cesium-container"] canvas');
    await expect(canvas).toBeVisible({timeout: 30_000});

    await page.evaluate(() => {
      (window as unknown as {__canvasRef?: Element | null}).__canvasRef =
        document.querySelector('[data-testid="cesium-container"] canvas');
    });

    for (const tool of ["measure", "area", "annotate", "profile", "altitude", "navigate"]) {
      await page.getByTestId(`tool-btn-${tool}`).click();
    }

    const sameNode = await page.evaluate(() => {
      const w = window as unknown as {__canvasRef?: Element | null};
      return w.__canvasRef === document.querySelector('[data-testid="cesium-container"] canvas');
    });
    expect(sameNode).toBe(true);
    expect(await page.locator('script[src="/cesium/Cesium.js"]').count()).toBe(1);
  });

  test("les outils non implementes sont masques", async ({page}) => {
    await openCesium(page);
    for (const hidden of ["leveling", "volume", "dtm"]) {
      await expect(page.getByTestId(`tool-btn-${hidden}`)).toHaveCount(0);
    }
  });
});
