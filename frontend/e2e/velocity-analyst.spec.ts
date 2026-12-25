import { expect, test } from "@playwright/test";
import { resolve } from "node:path";
import { readFileSync } from "node:fs";
import { openTab, readJson, REPO } from "./helpers";
import type { Project } from "../src/api/types";

test("all six analyst briefs and full-weight unknown ranges survive profile changes and export", async ({ page, request }) => {
  const project = readJson(resolve(REPO, "examples/velocity_100k_winners_analyst_2026/project.json")) as Project;
  const imported = await request.post("/api/projects/import", { data: project });
  expect([201, 409]).toContain(imported.status());
  const before = await (await request.get(`/api/projects/${project.id}`)).json() as { fingerprint: string };
  await page.goto(`/#/p/${project.id}`);
  await openTab(page, "Results");
  const table = page.getByRole("table", { name: "Attainable score ranges" });
  await expect(table).toBeVisible();
  await expect(table.getByRole("rowheader")).toHaveCount(6);
  await expect(table).toContainText("0.3500 to 0.5000");
  await expect(page.getByRole("article", { name: "Scentsation analyst assessment" })).toContainText("Controlled retail validation");
  await expect(page.getByRole("article", { name: "NextPlay (Pollsport) analyst assessment" })).toContainText("monetisation");
  await page.getByLabel("Weight profile", { exact: true }).selectOption("technical");
  await expect(table).toContainText("0.4575 to 0.5475");
  await page.getByLabel("Weight profile", { exact: true }).selectOption("commercial");
  await expect(table).toContainText("0.4350 to 0.6150");
  const downloaded = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download screening report", exact: true }).click();
  const download = await downloaded;
  const path = await download.path();
  expect(path).not.toBeNull();
  const html = readFileSync(path, "utf-8");
  expect(html).toContain("Attainable score range");
  expect(html).toContain("Scentsation: analyst assessment");
  expect(html).toContain("Generalist pre-seed / seed");
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(table).toBeVisible();
  expect(await page.locator(".editor-main").evaluate(element => element.getBoundingClientRect().width)).toBeLessThanOrEqual(390);
  await openTab(page, "Measurements");
  await expect(page.getByRole("combobox", { name: "Scentsation on Scalable unit economics", exact: true })).toHaveValue("");
  await expect(page.getByRole("combobox", { name: "Scentsation on Scalable unit economics", exact: true }).getByRole("option", { name: "Unknown — evidence needed" })).toHaveCount(1);
  const after = await (await request.get(`/api/projects/${project.id}`)).json() as { fingerprint: string };
  expect(after.fingerprint).toBe(before.fingerprint);
});

test("the Velocity start card opens Analyst Results with unknown ratings shown as an open state", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: /^Pre-seed screening: Velocity winners/ }).click();
  const existing = page.getByRole("button", { name: "Open the existing one" });
  // The first test may already have stored this project; then the example offers to open it.
  await Promise.race([page.waitForURL(/#\/p\//), existing.waitFor()]);
  if (await existing.isVisible()) await existing.click();
  await page.waitForURL(/#\/p\//);
  await page.getByRole("banner").getByRole("link", { name: "Workings", exact: true }).click(); // it opens in Read
  await page.getByRole("tab", { name: "Results", exact: true }).click(); // and Workings on Points
  await expect(page.getByRole("button", { name: "Workings" })).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByRole("tab", { name: "Results", exact: true })).toHaveAttribute("aria-selected", "true");
  await expect(page.getByRole("table", { name: "Attainable score ranges" })).toBeVisible();
  await expect(page.getByText("12 ratings are unknown: evidence needed.", { exact: false }).first()).toBeVisible();
  await expect(page.getByText("This model is incomplete", { exact: false })).toHaveCount(0);
  const problems = page.getByRole("complementary", { name: "Problems" });
  await expect(problems.getByLabel("12 unknown")).toBeVisible();
  await expect(problems.locator(".badge.bad")).toHaveCount(0);
  await problems.getByRole("button", { name: /^Show \d+ notes?$/ }).click();
  await expect(problems.getByRole("button", { name: /Scentsation · Scalable unit economics$/ })).toBeVisible();
  await expect(problems.getByText("'scentsation'", { exact: false })).toHaveCount(0); // names, not ids
  // The example's own dossier is offered in one action; no file picker needed.
  await page.getByRole("tab", { name: "Evidence", exact: true }).click();
  await page.getByRole("button", { name: "Open the study's evidence" }).click();
  await expect(page.getByText("Venture screening: Velocity winners (analyst assessment)", { exact: false }).first()).toBeVisible();
  await expect(page.getByRole("button", { name: "Open the study's evidence" })).toHaveCount(0);
});
