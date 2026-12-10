import {test, expect} from "@playwright/test";
import {seedUser} from "./helpers";

test.describe("Projets — aucun code confidentiel cote navigateur", () => {
  test.beforeEach(async ({page}) => {
    await seedUser(page, "ceo");
    await page.addInitScript(() => {
      sessionStorage.removeItem("btp_local_projects_v2");
      sessionStorage.removeItem("btp_local_current_project_id_v2");
    });
  });

  test("le modale de creation ne demande aucun code", async ({page}) => {
    await page.goto("/projets");
    await page.getByRole("button", {name: /Nouveau projet/}).click();
    await expect(page.locator('input[type="password"]')).toHaveCount(0);
    await expect(page.getByText(/1234/)).toHaveCount(0);
    await expect(page.getByText(/Données de démonstration — non réelles/i).first()).toBeVisible();
  });

  test("la suppression ne demande aucun code", async ({page}) => {
    await page.goto("/projets");
    await page.getByTitle("Supprimer").first().click();
    await expect(page.locator('input[type="password"]')).toHaveCount(0);
    await expect(page.getByText(/1234/)).toHaveCount(0);
  });
});
