import {test, expect} from "@playwright/test";
import {seedUser} from "./helpers";

test.describe("Thème et internationalisation", () => {
  test.beforeEach(async ({page}) => {
    await seedUser(page, "ceo");
  });

  test("thème sombre par défaut", async ({page}) => {
    await page.goto("/dashboard/ceo", {waitUntil: "domcontentloaded"});
    const html = page.locator("html");
    await expect(html).toHaveClass(/dark/);
    await expect(html).toHaveAttribute("data-theme", "dark");
  });

  test("bascule clair/sombre et persistance", async ({page}) => {
    await page.goto("/dashboard/ceo", {waitUntil: "domcontentloaded"});
    const html = page.locator("html");

    await page.getByTestId("theme-toggle").click();
    await expect(html).toHaveClass(/light/);
    await expect(html).toHaveAttribute("data-theme", "light");

    await page.reload({waitUntil: "domcontentloaded"});
    await expect(html).toHaveClass(/light/);
    await expect(html).toHaveAttribute("data-theme", "light");
  });

  test("arabe : direction RTL, langue et libellés", async ({page}) => {
    await page.goto("/dashboard/ceo", {waitUntil: "domcontentloaded"});
    const html = page.locator("html");

    await page.getByTestId("language-select").selectOption("ar");
    await expect(html).toHaveAttribute("dir", "rtl");
    await expect(html).toHaveAttribute("lang", "ar");
    await expect(page.getByText("لوحة القيادة").first()).toBeVisible();

    await page.reload({waitUntil: "domcontentloaded"});
    await expect(html).toHaveAttribute("dir", "rtl");
    await expect(page.getByText("لوحة القيادة").first()).toBeVisible();
  });

  test("anglais puis retour au français", async ({page}) => {
    await page.goto("/dashboard/ceo", {waitUntil: "domcontentloaded"});
    const html = page.locator("html");

    await page.getByTestId("language-select").selectOption("en");
    await expect(html).toHaveAttribute("dir", "ltr");
    await expect(page.getByText("Dashboard").first()).toBeVisible();

    await page.getByTestId("language-select").selectOption("fr");
    await expect(html).toHaveAttribute("dir", "ltr");
    await expect(page.getByText("Tableau de bord").first()).toBeVisible();
  });

  test("OpenClaw affiche une aide en ligne, sans dialogue natif", async ({page}) => {
    let dialogOpened = false;
    page.on("dialog", async (dialog) => {
      dialogOpened = true;
      await dialog.dismiss();
    });

    await page.goto("/dashboard/ceo", {waitUntil: "domcontentloaded"});
    await page.getByRole("button", {name: "OpenClaw"}).click();
    await expect(page.getByText(/OpenClaw : connexion à configurer/i)).toBeVisible();
    expect(dialogOpened).toBe(false);
  });
});
