import { expect, test, type APIRequestContext, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import type { ProjectDocument } from "../src/api/types";
import { openTab, saveState, openExampleWorkings, storedFile } from "./helpers";
const id = "nz_venture_screening_study";
async function gallery(page: Page) {
  await page.goto("/"); await openExampleWorkings(page, "Venture screening");
  await expect(page.getByRole("table", { name: "Screening summary", exact: true })).toBeVisible();
}
async function snapshot(request: APIRequestContext) {
  const response = await request.get(`/api/projects/${id}`);
  return { body: await response.json() as ProjectDocument, etag: response.headers().etag, file: await storedFile(request, id) };
}
async function report(page: Page) {
  const pending = page.waitForEvent("download"); await page.getByRole("button", { name: "Download screening report", exact: true }).click();
  const download = await pending, path = await download.path(); if (!path) throw Error("Download missing");
  return { name: download.suggestedFilename(), text: readFileSync(path, "utf8") };
}

test("the Analyst view downloads one self-contained report, is blocked during a what-if trial, and never changes the study", async ({ page, request }) => {
  test.setTimeout(120_000); await gallery(page);
  const before = await snapshot(request), writes: string[] = [];
  page.on("request", value => { if (value.url().endsWith("/api/edit") || ["PUT", "DELETE"].includes(value.method()) && value.url().includes(`/api/projects/${id}`)) writes.push(value.url()); });
  const first = await report(page);
  expect(first.name).toBe("screening-report.html");
  expect(first.text.startsWith("<!doctype html>")).toBe(true);
  for (const text of ["Venture screening: NZ startups", "Technical/IP-led", "Commercial/traction-led", "This report supports a screening decision.", "not investment advice, not a prediction of success", "Fails: Stage at most Series A", "Partner comparison", "No evidence dossier was supplied."]) expect(first.text).toContain(text);
  expect(first.text).not.toMatch(/<script|<link|<img|\bsrc=|\bhref=|@import|url\(/i);
  expect(first.text).not.toContain("Generated on");
  expect(first.text).toContain(before.body.fingerprint);
  // A typed date and notes are printed as text in that one file; clearing them restores the bytes.
  await page.getByLabel("Report date (optional)").fill("2026-12-23");
  await page.getByLabel("Notes to print (optional): up to 20 lines of 300 characters").fill("For the <b>Monday</b> meeting.\n\nPartners only.");
  await openTab(page, "Sensitivity"); await openTab(page, "Results");  // looking elsewhere keeps what was typed
  await expect(page.getByLabel("Report date (optional)")).toHaveValue("2026-12-23");
  const dated = await report(page);
  for (const text of ["<strong>Generated on:</strong> 2026-12-23", "<li>For the &lt;b&gt;Monday&lt;/b&gt; meeting.</li><li>Partners only.</li>"]) expect(dated.text).toContain(text);
  await page.getByLabel("Report date (optional)").fill(""); await page.getByLabel("Notes to print (optional): up to 20 lines of 300 characters").fill("");
  expect((await report(page)).text).toBe(first.text);
  // With the study's evidence open, the same button carries it into the report.
  await openTab(page, "Evidence"); await page.getByRole("button", { name: "Open the study's evidence", exact: true }).click();
  await expect(page.getByLabel("Evidence claims", { exact: true })).toBeVisible(); await openTab(page, "Results");
  const withEvidence = await report(page);
  expect(withEvidence.text).toContain("71 of 128 scored ratings rest on judgement alone (71 of 112 qualitative or ordinal ratings); 2 claims not yet reviewed; the count may change.");
  expect(withEvidence.text).toContain("Judgement-only ratings: 71 of 128 scored ratings (55.47%); 71 of 112 qualitative or ordinal ratings (63.39%); 2 claims not yet reviewed; the count may change.");
  expect(withEvidence.text).toContain("Claims: 154");
  expect(withEvidence.text).toContain("<strong>Latest source date:</strong> 2026-11-04");
  expect(withEvidence.text).toContain("<strong>Latest recorded review:</strong> 2026-11-04 (Study author (illustrative review))");
  expect(withEvidence.text).not.toContain("Judgement-only count: pending review");
  expect(withEvidence.text).not.toContain("Human review date (latest recorded)");
  expect(withEvidence.text).not.toContain("Evidence reviewed as of");
  // A what-if trial blocks the download with the same Reset message as every other download.
  await page.getByText("What-if weights", { exact: true }).click();
  await expect(page.getByRole("slider", { name: "What-if Team", exact: true })).toBeVisible();
  await page.getByRole("slider", { name: "What-if Team", exact: true }).focus(); await page.keyboard.press("Home");
  await expect(page.getByRole("button", { name: "Download screening report", exact: true })).toBeDisabled();
  await expect(page.getByText("Reset what-if to download the saved model", { exact: true }).first()).toBeVisible();
  await page.getByRole("button", { name: "Reset", exact: true }).click();
  await expect(page.getByRole("button", { name: "Download screening report", exact: true })).toBeEnabled();
  expect((await report(page)).text).toBe(withEvidence.text);  // Reset restores the exact saved report
  const after = await snapshot(request);
  expect(after.body).toEqual(before.body); expect(after.etag).toBe(before.etag); expect(after.file.equals(before.file)).toBe(true);
  expect(writes).toEqual([]);
  await expect(saveState(page)).toHaveText("All changes saved"); await expect(page.getByRole("button", { name: "Undo", exact: true })).toBeDisabled();
});

test("the Analyst view downloads one company's screening memo; a recommendation appears only from a decision record", async ({ page, request }) => {
  test.setTimeout(120_000); await gallery(page);
  const before = await snapshot(request);
  const memo = async () => {
    const pending = page.waitForEvent("download"); await page.getByRole("button", { name: "Download screening memo", exact: true }).click();
    const download = await pending, path = await download.path(); if (!path) throw Error("Download missing");
    return { name: download.suggestedFilename(), text: readFileSync(path, "utf8") };
  };
  await page.getByRole("combobox", { name: "Memo for", exact: true }).selectOption({ label: "Upstock" });
  const bare = await memo();
  expect(bare.name).toBe("brief-upstock.html");
  for (const text of ["<h1>Screening memo: Upstock</h1>", "No decision recorded.", "Assessment by area", "Not assessed", "Round size, valuation, cap table and terms"]) expect(bare.text).toContain(text);
  expect(bare.text).not.toMatch(/<script|<link|<img|\bsrc=|@import|url\(/i);
  await page.getByLabel(/Decision record/).setInputFiles(fileURLToPath(new URL("../../examples/nz_venture_screening/decision.json", import.meta.url)));
  await expect(page.getByText("Uses decision.json; it is verified before it is shown.", { exact: true })).toBeVisible();
  const decided = await memo();
  expect(decided.text).toContain("Selected: Upstock.");
  expect(decided.text).not.toContain("No decision recorded.");
  const after = await snapshot(request);
  expect(after.body).toEqual(before.body); expect(after.file.equals(before.file)).toBe(true);
});
