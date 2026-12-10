import {Buffer} from "node:buffer";
import {test, expect} from "@playwright/test";
import {seedUser} from "./helpers";

const cors = {
  "content-type": "application/json",
  "access-control-allow-origin": "http://localhost:3000",
  "access-control-allow-credentials": "true",
};

const XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";

test("comparaison BPDE : résumé et anomalies affichés", async ({page}) => {
  await seedUser(page, "ceo");
  await page.route("**/api/projects/**/bpde/compare", async (route) => {
    await route.fulfill({
      status: 201,
      headers: cors,
      body: JSON.stringify({
        summary: {
          total_lignes: 3,
          total_estime: 1000,
          total_propose: 1100,
          total_recalcule: 1120,
          erreurs_calcul: 1,
          ecarts_quantite: 0,
          ecarts_prix_unitaire: 0,
          lignes_supplementaires: 0,
          lignes_manquantes: 0,
        },
        lines: [
          {numero: "1.1", designation: "Terrassement", statut: "CONFORME", mt_estime: 500, mt_propose: 500, mt_recalcule: 500, erreur_arithmetique: false},
          {numero: "1.2", designation: "Chaussée", statut: "ERREUR_CALCUL", mt_estime: 500, mt_propose: 600, mt_recalcule: 620, erreur_arithmetique: true},
          {numero: "1.3", designation: "Signalisation", statut: "CONFORME", mt_estime: 0, mt_propose: 0, mt_recalcule: 0, erreur_arithmetique: false},
        ],
        report_filename: "bpde_1_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.xlsx",
        offer_label: "Entreprise test",
      }),
    });
  });

  await page.goto("/workflow/etape/appel-d-offres", {waitUntil: "domcontentloaded"});

  await page.getByTestId("bpde-file").setInputFiles({name: "bpde.xlsx", mimeType: XLSX, buffer: Buffer.from("x")});
  await page.getByTestId("offer-file").setInputFiles({name: "offre.xlsx", mimeType: XLSX, buffer: Buffer.from("x")});
  await page.getByTestId("bpde-compare").click();

  const result = page.getByTestId("bpde-result");
  await expect(result).toBeVisible({timeout: 15_000});
  await expect(result).toContainText("Total estimé");
  await expect(result).toContainText("1 erreur(s) de calcul");
  await expect(page.getByTestId("bpde-anomaly")).toHaveCount(1);
  await expect(page.getByTestId("bpde-anomaly")).toContainText("ERREUR_CALCUL");
  await expect(page.getByTestId("bpde-download")).toBeVisible();
});
