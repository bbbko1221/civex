import {test, expect, type Page} from "@playwright/test";

const cors = {
  "content-type": "application/json",
  "access-control-allow-origin": "http://localhost:3000",
  "access-control-allow-credentials": "true",
};

async function routeMe(page: Page, getAuthed: () => boolean) {
  await page.route("**/api/auth/me", async (route) => {
    if (getAuthed()) {
      await route.fulfill({
        status: 200,
        headers: cors,
        body: JSON.stringify({id: 1, email: "ceo@civex.ma", name: "Direction", role: "ceo"}),
      });
    } else {
      await route.fulfill({status: 401, headers: cors, body: JSON.stringify({detail: "Non authentifié"})});
    }
  });
}

test("acces non authentifie au tableau de bord redirige vers /login", async ({page}) => {
  await routeMe(page, () => false);
  await page.goto("/dashboard/ceo", {waitUntil: "domcontentloaded"});
  await expect(page).toHaveURL(/\/login/);
});

test("connexion serveur : le formulaire mene au tableau de bord", async ({page}) => {
  let authed = false;
  await routeMe(page, () => authed);
  await page.route("**/api/auth/login", async (route) => {
    authed = true;
    await route.fulfill({
      status: 200,
      headers: cors,
      body: JSON.stringify({id: 1, email: "ceo@civex.ma", name: "Direction", role: "ceo"}),
    });
  });

  await page.goto("/login", {waitUntil: "domcontentloaded"});
  await page.locator('input[type="email"]').fill("ceo@civex.ma");
  await page.locator('input[type="password"]').fill("CeoPass123!");
  await page.getByRole("button", {name: "Se connecter"}).click();

  await expect(page).toHaveURL(/\/dashboard/);
});

test("identifiants refuses : message d'erreur, pas de redirection", async ({page}) => {
  await routeMe(page, () => false);
  await page.route("**/api/auth/login", async (route) => {
    await route.fulfill({status: 401, headers: cors, body: JSON.stringify({detail: "Identifiants invalides"})});
  });

  await page.goto("/login", {waitUntil: "domcontentloaded"});
  await page.locator('input[type="email"]').fill("ceo@civex.ma");
  await page.locator('input[type="password"]').fill("faux");
  await page.getByRole("button", {name: "Se connecter"}).click();

  await expect(page.getByText(/Email ou mot de passe incorrect/i)).toBeVisible();
  await expect(page).toHaveURL(/\/login/);
});
