// Capture the current, full-criteria analyst case using a disposable application store.
// Run after `npm --prefix frontend run build`; no source project is edited. `--out <folder>` saves elsewhere.
import { chromium } from "../frontend/node_modules/playwright-core/index.mjs";
import { spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";

const root = resolve(import.meta.dirname, "..");
const at = process.argv.indexOf("--out");
const out = resolve(root, at > 0 ? process.argv[at + 1] : "docs/images/readme");
const url = `http://127.0.0.1:${process.env.MCDA_CAPTURE_PORT ?? 8822}`;
const store = mkdtempSync(join(tmpdir(), "vf-analyst-"));
const server = spawn(process.env.MCDA_PYTHON ?? join(root, ".venv/bin/python"),
  ["-m", "mcda_studio", "serve", "--store", store, "--port", new URL(url).port, "--frontend", join(root, "frontend/dist")],
  { cwd: root, stdio: "ignore" });
let browser;
try {
  let ready = false;
  for (let attempt = 0; attempt < 100; attempt++) {
    try { if ((await fetch(`${url}/api/health`)).ok) { ready = true; break; } } catch { /* starting */ }
    await new Promise(resolve => setTimeout(resolve, 300));
  }
  if (!ready) throw new Error("Capture server did not start");
  browser = await chromium.launch(process.env.MCDA_CHROMIUM ? { executablePath: process.env.MCDA_CHROMIUM } : {});
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, colorScheme: "light" });
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  mkdirSync(out, { recursive: true });
  const shot = async name => {
    const checks = page.getByText("Hide details", { exact: true });
    if (await checks.count()) await checks.first().click();
    await page.waitForLoadState("networkidle");
    // "Checking the judgement…", "Inspecting evidence…": a request may only start after a short pause.
    await page.waitForTimeout(300);
    await page.waitForFunction(() => !/(Checking|Preparing|Inspecting|Calculating|Loading)[^\n]*…/.test(document.body.innerText), null, { timeout: 60_000 });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: join(out, `current-${name}.jpg`), type: "jpeg", quality: 85 });
  };
  const tab = async name => { await page.getByRole("tab", { name, exact: true }).click(); await page.waitForLoadState("networkidle"); };
  await page.goto(url);
  await page.getByRole("button", { name: "Examples…" }).click();
  await page.getByRole("button", { name: /^Add to my projects: Venture screening: Velocity winners \(analyst assessment\)/ }).click();
  await page.waitForURL(/#\/p\//);
  // The example opens in Read; the build screens are in Edit.
  await page.getByRole("link", { name: "Edit the model", exact: true }).click();
  await tab("Model");
  await shot("model");
  await tab("Evidence");
  await page.getByLabel("Evidence dossier or review workspace").setInputFiles(join(root, "examples/velocity_100k_winners_analyst_2026/evidence.json"));
  // One company's claims, with their sources and rationales, at the top of the picture.
  const claims = page.locator("details").filter({ has: page.locator("summary", { hasText: /^Claims$/ }) }).first();
  await claims.locator("summary").click();
  await claims.evaluate(el => el.scrollIntoView({ block: "start" }));
  await shot("evidence");
  await tab("Measurements");
  await shot("measurements");
  await tab("Judgement");
  await page.getByText("Preparing the aids for the weights…").waitFor({ state: "detached", timeout: 60_000 });
  await page.getByRole("button", { name: "Clear the record" }).evaluate(el => el.scrollIntoView({ block: "start" }));
  await shot("weights");
  await tab("Results");
  await page.getByRole("table", { name: "Attainable score ranges" }).waitFor();
  await page.getByRole("heading", { name: "Screening summary", exact: true }).scrollIntoViewIfNeeded();
  await shot("results");
  await page.getByRole("article", { name: "Deployable Space Optics analyst assessment" }).evaluate(el => el.scrollIntoView({ block: "start" }));
  await shot("brief");
  await page.emulateMedia({ colorScheme: "dark" });
  await page.getByRole("heading", { name: "Screening with unknown ratings" }).scrollIntoViewIfNeeded();
  await shot("dark");
  await page.setViewportSize({ width: 390, height: 844 });
  const mobileWidth = await page.locator(".editor-main").evaluate(element => element.getBoundingClientRect().width);
  if (mobileWidth > 390) throw new Error(`Mobile workspace overflowed: ${mobileWidth}`);
  await shot("mobile");
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.emulateMedia({ colorScheme: "light" });
  await page.goto(pathToFileURL(join(root, "cases/5-velocity-100k-winners/analyst-2026/screening-report.html")).href);
  await page.getByRole("heading", { name: "Screening summary by profile" }).scrollIntoViewIfNeeded();
  await shot("report");
  if (errors.length) throw new Error(errors.join("\n"));
  console.log("Captured current analyst screens; no browser page errors.");
} finally {
  await browser?.close();
  server.kill();
  rmSync(store, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }); // Windows can hold the store briefly
}
