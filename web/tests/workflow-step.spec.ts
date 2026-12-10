import {test, expect} from "@playwright/test";
import {seedUser} from "./helpers";

test.describe("Workflow — etat reinitialise entre les etapes", () => {
  test.beforeEach(async ({page}) => {
    await seedUser(page, "ceo");
  });

  test("les actions affichees sont celles de l'etape visitee", async ({page}) => {
    await page.goto("/workflow/etape/etudes-preliminaires");
    const firstStepAction = page.getByText("Collecte de données").first();
    await expect(firstStepAction).toBeVisible();

    await page.getByRole("link", {name: /Topographie/}).click();
    await expect(page).toHaveURL(/workflow\/etape\/topographie/);
    await expect(page.getByText("Collecte de données")).toHaveCount(0);
    await expect(page.getByText("Import des fichiers topographiques").first()).toBeVisible();
  });
});
