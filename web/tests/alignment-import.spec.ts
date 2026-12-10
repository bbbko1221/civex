import {Buffer} from "node:buffer";
import {test, expect} from "@playwright/test";
import {seedUser} from "./helpers";

const cors = {
  "content-type": "application/json",
  "access-control-allow-origin": "http://localhost:3000",
  "access-control-allow-credentials": "true",
};

test("import du tracé : l'analyse s'affiche après l'envoi", async ({page}) => {
  await seedUser(page, "ceo");
  await page.route("**/api/projects/**/alignments/import", async (route) => {
    await route.fulfill({
      status: 201,
      headers: cors,
      body: JSON.stringify({
        format: "kml",
        point_count: 3,
        length_m: 1500,
        version: 1,
        source_crs: "EPSG:4326",
      }),
    });
  });

  await page.goto("/workflow/etape/trace-en-plan", {waitUntil: "domcontentloaded"});

  await page.getByTestId("alignment-file").setInputFiles({
    name: "trace.kml",
    mimeType: "application/xml",
    buffer: Buffer.from("<kml/>"),
  });
  await page.getByTestId("alignment-upload").click();

  const result = page.getByTestId("alignment-result");
  await expect(result).toBeVisible({timeout: 15_000});
  await expect(result).toContainText("Tracé importé");
  await expect(result).toContainText("Longueur 1.500 km");
  await expect(result).toContainText("KML");
});
