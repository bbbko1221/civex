import {expect, type Page, test} from "@playwright/test";

export async function seedUser(page: Page, role = "ceo") {
  await page.addInitScript((userRole) => {
    sessionStorage.setItem(
      "btp_user",
      JSON.stringify({
        id: "1",
        email: `${userRole}@civex.test`,
        name: userRole,
        role: userRole,
        avatar: userRole.slice(0, 2).toUpperCase(),
      }),
    );
  }, role);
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
