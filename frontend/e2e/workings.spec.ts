import AxeBuilder from "@axe-core/playwright";
import { expect, test, type APIRequestContext, type Page } from "@playwright/test";
import type { Project } from "../src/api/types";
import { openTab, readJson, REPO, saveState } from "./helpers";
import { resolve } from "node:path";

// The exact workings behind Read: each link lands on the working for the number beside it, and
// Back returns to the same company and partner.
const load = (name: string) => readJson(resolve(REPO, "examples", name, "project.json")) as Project;
const study = load("nz_venture_screening"), velocity = load("velocity_100k_winners_analyst_2026");

async function openRead(page: Page, request: APIRequestContext, name: string, project: Project, path: string, partner: string) {
  expect([201, 409]).toContain((await request.post(`/api/examples/${name}/import`)).status());
  await page.goto(`/#/p/${project.id}/read${path}?partner=${partner}`);
  await expect(page.locator(".reader h1")).toBeVisible({ timeout: 20_000 });
  await expect(page.locator(".reader").getByRole("status")).toHaveCount(0, { timeout: 20_000 });
}
const strip = (page: Page) => page.getByRole("region", { name: "Workings", exact: true });
async function back(page: Page, name: string, partner: string, how: "strip" | "browser") {
  if (how === "strip") await strip(page).getByRole("button", { name: `← Back to ${name}` }).click(); else await page.goBack();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(name);
  await expect(page.getByRole("button", { name: partner, exact: true })).toHaveAttribute("aria-pressed", "true");
}
const cells = (page: Page, table: string, row: string | RegExp) => page.getByRole("table", { name: table }).getByRole("row", { name: row });

test("the points behind a company's number", async ({ page, request }) => {
  await openRead(page, request, "nz_venture_screening", study, "/company/upstock", "technical_ip");
  await page.getByRole("link", { name: "See how the 66 was worked out" }).click();
  await expect(page.getByRole("heading", { name: "How Upstock's 66 was worked out" })).toBeFocused();
  await expect(page.getByText("Upstock earned 66.2 of 100 points")).toBeVisible();
  await expect(cells(page, "Points for Upstock", /^Hard to copy/)).toContainText("Claimed, no protectable asset2.9 of 11.5");
  await expect(cells(page, "Points for Upstock", /^Market size/)).toContainText("37.885 US$ bn6.5 of 7.1");
  await expect(cells(page, "Points for Upstock", /^Team/)).toContainText("21.1 of 30.0");
  await expect(page.getByRole("table", { name: "Points for Upstock" }).locator("tbody tr:not(.points-group)")).toHaveCount(16);
  // No analysis tab claims to be the one shown, and all of them are still there.
  await expect(page.getByRole("tab", { selected: true })).toHaveCount(0); await expect(page.getByRole("tab")).toHaveCount(7);
  await back(page, "Upstock", "Technical partner", "strip");
});

test("the re-runs behind first place", async ({ page, request }) => {
  await openRead(page, request, "nz_venture_screening", study, "/company/upstock", "commercial_traction");
  await page.getByRole("link", { name: "See what the re-runs change" }).click();
  const rows = page.getByRole("table", { name: "Re-runs for Upstock" }).locator("tbody tr");
  await expect(rows).toHaveCount(6, { timeout: 20_000 });
  for (const [index, first] of [["Technical partner", "97.2"], ["Commercial partner", "97.9"], ["Technical partner", "78.6"], ["Commercial partner", "86.2"], ["Technical partner", "40.8"], ["Commercial partner", "81.0"]].entries())
    await expect(rows.nth(index)).toHaveText(new RegExp(`${first[0] ?? ""}(being viewed)?${(first[1] ?? "").replace(".", "\\.")}`));
  await expect(page.locator("tr.viewed")).toHaveCount(3); await expect(page.locator("tr.viewed").first()).toContainText("Commercial partner");
  await back(page, "Upstock", "Commercial partner", "browser");
});

test("the change of weight opens Sensitivity on that rating, at the weight where it happens", async ({ page, request }) => {
  await openRead(page, request, "nz_venture_screening", study, "/company/upstock", "technical_ip");
  await page.getByRole("link", { name: "See that change" }).click();
  await expect(page.getByRole("tab", { name: "Sensitivity", exact: true })).toHaveAttribute("aria-selected", "true");
  await expect(page.getByLabel("Criterion to vary")).toHaveValue("problem_severity");
  await expect(page.getByLabel("The change you came to see")).toContainText("It would move to “Monitor” if “Need for it” carried 9 more of the 100 points.");
  await expect(page.getByLabel("Hypothetical local weight")).toHaveValue("0.4811");
  await back(page, "Upstock", "Technical partner", "browser");
});

test("a rating opens its own sources", async ({ page, request }) => {
  await openRead(page, request, "nz_venture_screening", study, "/company/hectre", "commercial_traction");
  await page.getByRole("link", { name: "Hard to copy" }).click();
  await expect(page.getByRole("tab", { name: "Evidence", exact: true })).toHaveAttribute("aria-selected", "true");
  const target = page.getByRole("heading", { name: "Differentiation and defensibility", exact: true }).and(page.locator(".evidence-target"));
  await expect(target).toBeFocused({ timeout: 20_000 }); await expect(target).toBeInViewport();
  await expect(page.locator(".evidence-company", { has: target })).toContainText("Hectre");
  await expect(saveState(page)).toHaveText("All changes saved"); // opening the example's own evidence changes nothing
  await back(page, "Hectre", "Commercial partner", "strip");
  // The points table leads to the same places, and Back still returns to the company in one step.
  await page.getByRole("link", { name: "See how the 59.9 was worked out" }).click();
  await page.getByRole("button", { name: "Sources for Customers" }).click();
  await expect(page.getByRole("heading", { name: "Customer validation" }).and(page.locator(".evidence-target"))).toBeFocused();
  await page.getByRole("button", { name: "Points", exact: true }).click();
  await page.getByRole("button", { name: "Change the weight of Customers" }).click();
  await expect(page.getByLabel("Criterion to vary")).toHaveValue("customer_validation");
  await back(page, "Hectre", "Commercial partner", "browser");
});

test("a link to a weight starts at its own baseline, not at an earlier link's change", async ({ page, request }) => {
  await openRead(page, request, "nz_venture_screening", study, "/company/upstock", "technical_ip");
  await page.getByRole("link", { name: "See that change" }).click();
  await expect(page.getByLabel("Hypothetical local weight")).toHaveValue("0.4811");
  await page.getByRole("button", { name: "Points", exact: true }).click();
  await page.getByLabel("Company to explain").selectOption("wych");
  await page.getByRole("button", { name: "Change the weight of Need for it" }).click();
  await expect(page.getByLabel("Criterion to vary")).toHaveValue("problem_severity");
  await expect(page.getByLabel("Hypothetical local weight")).toHaveValue("0.2069");
});

test("the shortlist's own workings", async ({ page, request }) => {
  await openRead(page, request, "nz_venture_screening", study, "", "commercial_traction");
  await page.getByRole("link", { name: "See how these were worked out" }).click();
  await expect(page.getByRole("table", { name: "Points for every company" }).locator("tbody tr")).toHaveText([/^Upstock/, /^Hectre.*59\.9$/, /^Wych/, /^Hnry/, /^Wellumio/, /^Scentian Bio/, /^Captivate/, /^Kea Aerospace/]);
  await strip(page).getByRole("button", { name: "← Back to the shortlist" }).click();
  await page.getByRole("link", { name: "See why some are too close to call" }).click();
  const groups = page.getByRole("table", { name: "Re-runs for every company" }).locator("tbody");
  await expect(groups).toHaveCount(3, { timeout: 20_000 }); await expect(groups.nth(1).getByRole("button")).toHaveCount(6);
  await page.goBack(); await expect(page.getByRole("heading", { level: 1 })).toHaveText(/^Upstock comes first/);
});

test("with ratings unknown the workings show ranges, and no order", async ({ page, request }) => {
  await openRead(page, request, "velocity_100k_winners_analyst_2026", velocity, "/company/pollsport", "technical");
  await page.getByRole("link", { name: "See how the range was worked out" }).click();
  await expect(cells(page, "Points for NextPlay", /^Money per sale/)).toContainText(/Unknown0\.0 to (\d+\.\d) of \1/);
  await back(page, "NextPlay", "Technical partner", "strip");
  await page.getByRole("link", { name: "See what the unknowns could change" }).click();
  const table = page.getByRole("table", { name: "What the unknowns could change for NextPlay" });
  await expect(table.locator("tbody tr")).toHaveCount(6); await expect(table.getByRole("row", { name: /^Scentsation/ })).toContainText("Always below it");
  await back(page, "NextPlay", "Technical partner", "browser");
});

for (const colorScheme of ["light", "dark"] as const) {
  test(`the new workings pass the accessibility rules and fit a phone (${colorScheme})`, async ({ page, request }) => {
    await page.emulateMedia({ colorScheme }); await page.setViewportSize({ width: 390, height: 844 });
    await openRead(page, request, "nz_venture_screening", study, "", "technical_ip");
    await openRead(page, request, "velocity_100k_winners_analyst_2026", velocity, "", "technical");
    for (const [project, item] of [[study, "upstock"], [velocity, "pollsport"]] as const) for (const path of ["points", `points/${item}`, "reruns", `reruns/${item}`]) {
      await page.goto(`/#/p/${project.id}/workings/${path}?from=read`);
      await expect(page.locator(".working-page table")).toBeVisible({ timeout: 20_000 });
      const { violations } = await new AxeBuilder({ page }).analyze();
      expect(violations.map(v => `${v.id}: ${v.nodes.map(n => n.target.join(" ")).join(", ")}`), path).toEqual([]);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), path).toBe(true);
    }
    await openTab(page, "Results"); await expect(page.locator(".working-page")).toHaveCount(0);
  });
}
