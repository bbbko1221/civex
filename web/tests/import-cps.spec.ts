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
  "Article 4 — Délais d'exécution",
  "Le délai global est de 120 jours calendaires.",
  "Article 23 — Dispositions finales",
  "Document de démonstration.",
].join("\n");

test("la page Importer expose les imports tracé et BPDE", async ({page}) => {
  await seedUser(page, "ceo");
  await page.goto("/import", {waitUntil: "domcontentloaded"});
  await expect(page.getByTestId("alignment-file")).toBeAttached();
  await expect(page.getByTestId("alignment-upload")).toBeVisible();
  await expect(page.getByTestId("bpde-file")).toBeVisible();
  await expect(page.getByTestId("bpde-compare")).toBeVisible();
});

test("la page CPS génère et affiche le document complet", async ({page}) => {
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

  await page.goto("/cps", {waitUntil: "domcontentloaded"});
  await page.getByTestId("cps-generate").click();

  await expect(page.getByTestId("cps-summary")).toContainText("23 article(s)");
  const content = page.getByTestId("cps-content");
  await expect(content).toBeVisible();
  await expect(content).toContainText("Article 1 — Objet du marché");
  await expect(content).toContainText("Article 23 — Dispositions finales");
  await expect(page.getByTestId("cps-download")).toBeVisible();
});
