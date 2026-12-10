import {expect, type Page, test} from "@playwright/test";

/**
 * Simule la session serveur : /api/auth/me renvoie l'utilisateur demandé.
 * L'état client est désormais dérivé du serveur, plus d'un stockage navigateur.
 */
export async function seedUser(page: Page, role = "ceo") {
  await page.route("**/api/auth/me", async (route) => {
    await route.fulfill({
      status: 200,
      headers: {
        "content-type": "application/json",
        "access-control-allow-origin": "http://localhost:3000",
        "access-control-allow-credentials": "true",
      },
      body: JSON.stringify({id: "1", email: `${role}@civex.test`, name: role, role}),
    });
  });
}

/** Ouvre le dashboard CEO et bascule en mode Cesium. Skip si le jeton est absent. */
export async function openCesium(page: Page) {
  await page.goto("/dashboard/ceo", {waitUntil: "domcontentloaded"});
  const cesiumButton = page.getByRole("button", {name: "Cesium", exact: true});
  await expect(cesiumButton).toBeVisible({timeout: 30_000});
  await cesiumButton.click();

  const unavailable = page.getByTestId("cesium-unavailable");
  const canvas = page.locator('[data-testid="cesium-container"] canvas');
  // Attend que l'état soit déterminé : overlay « Non disponible » ou canevas réel.
  await expect(unavailable.or(canvas).first()).toBeVisible({timeout: 30_000});
  if (await unavailable.isVisible().catch(() => false)) {
    test.skip(true, "Jeton Cesium absent : etat 'Non disponible — jeton Cesium requis' attendu.");
  }
}
