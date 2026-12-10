import {test, expect} from "@playwright/test";
import {seedUser} from "./helpers";

const cors = {
  "content-type": "application/json",
  "access-control-allow-origin": "http://localhost:3000",
  "access-control-allow-credentials": "true",
};

test("assistant RAG : réponse et sources affichées", async ({page}) => {
  await seedUser(page, "ceo");
  await page.route("**/api/rag/ask", async (route) => {
    await route.fulfill({
      status: 200,
      headers: cors,
      body: JSON.stringify({
        answer: "Le délai d'exécution est de 120 jours calendaires.",
        sources: [
          {title: "CPS RN12", article: "Article 2 Délais", page: 1, excerpt: "cent vingt jours", score: 1.4},
        ],
        mode: "extractive",
      }),
    });
  });

  await page.goto("/dashboard/ceo", {waitUntil: "domcontentloaded"});

  await page.getByTestId("assistant-input").fill("Quel est le délai d'exécution ?");
  await page.getByTestId("assistant-send").click();

  const answer = page.getByTestId("assistant-message");
  await expect(answer).toBeVisible({timeout: 15_000});
  await expect(answer).toContainText("120 jours");
  await expect(answer).toContainText("CPS RN12");
  await expect(answer).toContainText("Article 2 Délais");
});
