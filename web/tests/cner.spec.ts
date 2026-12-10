import {Buffer} from "node:buffer";
import {test, expect} from "@playwright/test";
import {seedUser} from "./helpers";

const cors = {
  "content-type": "application/json",
  "access-control-allow-origin": "http://localhost:3000",
  "access-control-allow-credentials": "true",
};

test("ressources CNER et import d'un recueil de trafic", async ({page}) => {
  await seedUser(page, "ceo");
  await page.route("**/api/cner/resources", async (route) => {
    await route.fulfill({
      status: 200,
      headers: cors,
      body: JSON.stringify({
        resources: [
          {key: "portal", label: "Portail CNER", url: "https://www.cner.ma", requires_login: false},
          {key: "sir", label: "SIR — information routière", url: "https://www.cner.ma", requires_login: true},
        ],
        note: "Pas d'API publique : liens via le portail officiel.",
      }),
    });
  });
  await page.route("**/api/cner/traffic", async (route) => {
    await route.fulfill({status: 200, headers: cors, body: JSON.stringify([])});
  });
  await page.route("**/api/cner/traffic/import", async (route) => {
    await route.fulfill({
      status: 201,
      headers: cors,
      body: JSON.stringify({imported: 1, updated: 0, total: 1}),
    });
  });

  await page.goto("/cner", {waitUntil: "domcontentloaded"});

  await expect(page.getByText("Portail CNER")).toBeVisible();
  await expect(page.getByRole("link", {name: /Ouvrir/}).first()).toHaveAttribute(
    "href",
    "https://www.cner.ma",
  );

  await page.getByTestId("cner-file").setInputFiles({
    name: "trafic_2024.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("year,road,section,tmg\n2024,RN12,PK1,8500\n"),
  });
  await page.getByTestId("cner-upload").click();

  await expect(page.getByTestId("cner-result")).toContainText("1 ligne(s) ajoutée(s)");
});
