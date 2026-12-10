import {test, expect} from "@playwright/test";
import {seedUser} from "./helpers";

const cors = {
  "content-type": "application/json",
  "access-control-allow-origin": "http://localhost:3000",
  "access-control-allow-credentials": "true",
};

test("la cloche affiche les éléments manquants venus de l'API", async ({page}) => {
  await seedUser(page, "ceo");
  await page.route("**/api/projects/**/notifications", async (route) => {
    await route.fulfill({
      status: 200,
      headers: cors,
      body: JSON.stringify([
        {
          id: 1,
          step: "topographie",
          requirement: "leve_topo",
          reason: "Pièce requise manquante : Levé topographique",
          severity: "blocking",
          status: "open",
        },
        {
          id: 2,
          step: "trace_en_plan",
          requirement: "trace_plan",
          reason: "Pièce requise manquante : Tracé en plan",
          severity: "blocking",
          status: "open",
        },
      ]),
    });
  });

  await page.goto("/dashboard/ceo", {waitUntil: "domcontentloaded"});

  await expect(page.getByTestId("notifications-count")).toHaveText("2");
  await page.getByTestId("notifications-bell").click();
  await expect(page.getByTestId("notifications-panel")).toBeVisible();
  await expect(page.getByTestId("notification-item")).toHaveCount(2);
  await expect(page.getByText(/Levé topographique/)).toBeVisible();
});
