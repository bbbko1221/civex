import {Buffer} from "node:buffer";
import {test, expect} from "@playwright/test";
import {seedUser} from "./helpers";

const cors = {
  "content-type": "application/json",
  "access-control-allow-origin": "http://localhost:3000",
  "access-control-allow-credentials": "true",
};

const CPS_TEXT = [
  "CAHIER DES PRESCRIPTIONS SPECIALES (CPS)",
  "Article 1 — Objet du marché",
  "Le présent cahier définit les conditions du projet.",
  "Article 23 — Dispositions finales",
  "Document de démonstration.",
].join("\n");

test("le tracé s'importe dans l'étape Tracé en plan", async ({page}) => {
  await seedUser(page, "ceo");
  await page.route("**/api/projects/**/alignments/import", async (route) => {
    await route.fulfill({
      status: 201,
      headers: cors,
      body: JSON.stringify({format: "kml", point_count: 3, length_m: 1500, version: 1, source_crs: "EPSG:4326"}),
    });
  });

  await page.goto("/workflow/etape/trace-en-plan", {waitUntil: "domcontentloaded"});
  await page.getByTestId("alignment-file").setInputFiles({
    name: "trace.kml",
    mimeType: "application/xml",
    buffer: Buffer.from("<kml/>"),
  });
  await page.getByTestId("alignment-upload").click();

  await expect(page.getByTestId("alignment-result")).toContainText("Tracé importé");
});

test("le CPS se génère dans l'étape Appel d'offres", async ({page}) => {
  await seedUser(page, "ceo");
  await page.route("**/api/projects/**/cps/generate", async (route) => {
    await route.fulfill({
      status: 200,
      headers: cors,
      body: JSON.stringify({
        filename: "cps_1_demo.txt",
        title: "CPS généré — RN12 Test",
        content: CPS_TEXT,
        articles: 23,
        warning: "Génération locale simulée — document à valider par l'ingénieur.",
      }),
    });
  });

  await page.goto("/workflow/etape/appel-d-offres", {waitUntil: "domcontentloaded"});
  await page.getByTestId("cps-generate").click();

  await expect(page.getByTestId("cps-summary")).toContainText("23 article(s)");
  await expect(page.getByTestId("cps-content")).toContainText("Article 1 — Objet du marché");
});

test("une pièce du workflow s'importe depuis l'ordinateur", async ({page}) => {
  await seedUser(page, "ceo");
  await page.route("**/api/projects/**/documents", async (route) => {
    await route.fulfill({
      status: 201,
      headers: cors,
      body: JSON.stringify({id: 1, step: "trace-en-plan", requirement: "custom", filename: "note.pdf", status: "received", version: 1}),
    });
  });

  await page.goto("/workflow/etape/trace-en-plan", {waitUntil: "domcontentloaded"});
  const fileInput = page.locator('[data-testid^="doc-file-"]').first();
  await expect(fileInput).toBeAttached();
  await fileInput.setInputFiles({name: "note.pdf", mimeType: "application/pdf", buffer: Buffer.from("%PDF-1.4")});

  await expect(page.getByText(/Pièce importée : note.pdf/)).toBeVisible({timeout: 15_000});
});
