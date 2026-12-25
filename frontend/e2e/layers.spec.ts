import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";
import type { Project } from "../src/api/types";
import { openTab, readJson, saveState, storedFile, VC_FILE } from "./helpers";

// The three layers of a project: their addresses, the Workings frame, and moving between them.
const source = readJson(VC_FILE) as Project;
const layer = (page: Page, name: string) => page.getByRole("group", { name: "Workspace view" }).getByRole("button", { name, exact: true });
const strip = (page: Page) => page.getByRole("region", { name: "Workings", exact: true });

test("Workings is marked, linkable, and one step back from Edit", async ({ page, request }) => {
  const project = { ...source, id: "layers-frame" };
  expect((await request.post("/api/projects/import", { data: project })).status()).toBe(201);
  await page.goto(`/#/p/${project.id}`);
  await expect(layer(page, "Edit")).toHaveAttribute("aria-pressed", "true"); await expect(strip(page)).toHaveCount(0);
  const background = () => page.locator(".editor").evaluate(node => getComputedStyle(node.querySelector(".editor-main") ?? node).backgroundColor + getComputedStyle(node).backgroundColor);
  const editBackground = await background();
  await openTab(page, "Weights");
  await layer(page, "Workings").click();
  await expect(strip(page)).toContainText("Workings"); expect(await background()).not.toBe(editBackground);
  await openTab(page, "Sensitivity");
  expect(new URL(page.url()).hash).toBe(`#/p/${project.id}/workings/sensitivity?from=edit`);
  await page.reload();
  await expect(page.getByRole("tab", { name: "Sensitivity", exact: true })).toHaveAttribute("aria-selected", "true");
  await strip(page).getByRole("button", { name: "← Back to Edit" }).click();
  await expect(layer(page, "Edit")).toHaveAttribute("aria-pressed", "true"); await expect(strip(page)).toHaveCount(0);
  // The browser's Back leaves Workings in one step, however many of its pages were opened.
  await openTab(page, "Alternatives"); await layer(page, "Workings").click(); await openTab(page, "Compare"); await openTab(page, "Evidence");
  await page.goBack();
  await expect(page.getByRole("tab", { name: "Alternatives", exact: true })).toHaveAttribute("aria-selected", "true");
});

test("moving between layers keeps unsaved edits, asks nothing and stores nothing", async ({ page, request }) => {
  const project = { ...source, id: "layers-unsaved" };
  expect((await request.post("/api/projects/import", { data: project })).status()).toBe(201);
  const before = await storedFile(request, project.id);
  await page.goto(`/#/p/${project.id}`); await openTab(page, "Alternatives");
  const name = page.getByLabel(/^Name of alternative/).first(); await name.fill("Renamed, not saved"); await name.press("Enter");
  await expect(saveState(page)).toHaveText("● Unsaved changes");
  await layer(page, "Workings").click(); await expect(strip(page)).toBeVisible();
  // Workings changes nothing: saving and undoing belong to Edit.
  for (const button of ["Undo", "Redo", "Save"]) await expect(page.getByRole("button", { name: button, exact: true })).toBeDisabled();
  await page.keyboard.press("Control+s"); await page.keyboard.press("Control+z");
  await page.goBack(); await expect(layer(page, "Edit")).toHaveAttribute("aria-pressed", "true");
  await page.goForward(); await expect(strip(page)).toBeVisible();
  await strip(page).getByRole("button", { name: "← Back to Edit" }).click();
  await expect(page.getByRole("dialog")).toHaveCount(0); await expect(saveState(page)).toHaveText("● Unsaved changes");
  await openTab(page, "Alternatives"); await expect(page.getByLabel("Name of alternative Renamed, not saved")).toBeVisible();
  expect((await storedFile(request, project.id)).equals(before)).toBe(true);
  // Leaving the project still asks.
  await page.getByRole("button", { name: "← Projects" }).click();
  await expect(page.getByRole("dialog", { name: "Unsaved changes" })).toBeVisible();
});

test("a change asked for in Workings is made in Edit", async ({ page, request }) => {
  const project = { ...source, id: "layers-default-method" };
  expect((await request.post("/api/projects/import", { data: project })).status()).toBe(201);
  await page.goto(`/#/p/${project.id}/workings`);
  await page.locator("details.analysis-advanced > summary").click();
  await page.getByLabel("Method", { exact: true }).selectOption("smaa2");
  await page.getByRole("button", { name: "Use viewed method as saved default" }).click();
  await expect(layer(page, "Edit")).toHaveAttribute("aria-pressed", "true");
  await expect(saveState(page)).toHaveText("● Unsaved changes");
  await expect(page.getByRole("button", { name: "Undo", exact: true })).toBeEnabled();
});

for (const colorScheme of ["light", "dark"] as const) {
  test(`the grey Workings page keeps readable contrast (${colorScheme})`, async ({ page, request }) => {
    test.setTimeout(120_000); await page.emulateMedia({ colorScheme, reducedMotion: "reduce" });
    const project = { ...source, id: `layers-contrast-${colorScheme}` };
    expect((await request.post("/api/projects/import", { data: project })).status()).toBe(201);
    await page.goto(`/#/p/${project.id}/workings`); await expect(strip(page)).toBeVisible();
    const faults: string[] = [];
    for (const name of await page.getByRole("tab").allTextContents()) {
      await openTab(page, name); await page.waitForTimeout(250); await page.waitForLoadState("networkidle");
      const { violations } = await new AxeBuilder({ page }).withRules(["color-contrast"]).analyze();
      faults.push(...violations.flatMap(v => v.nodes.map(n => `${name}: ${n.target.join(" ")} ${n.any[0]?.message ?? ""}`)));
    }
    expect(faults).toEqual([]);
  });
}
