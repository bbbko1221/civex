import {type Page, test} from "@playwright/test";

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
  const unavailable = page.getByTestId("cesium-unavailable");
  if (await unavailable.isVisible().catch(() => false)) {
    test.skip(true, "Jeton Cesium absent : etat 'Non disponible — jeton Cesium requis' attendu.");
  }
  await page.getByRole("button", {name: "Cesium", exact: true}).click();
}
