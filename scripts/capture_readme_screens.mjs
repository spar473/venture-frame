// Regenerates the README tour screenshots from the real application. Not run in CI.
//
//   node scripts/capture_readme_screens.mjs [--out docs/images/readme] [--python .venv/bin/python]
//
// Starts `mcda serve` on a throw-away project folder, adds the two bundled Velocity (Case 5)
// projects (the main project and its evidence-only view), walks the tour and saves each screen at
// 1440x900 in the light theme. It also saves Case 5's report preview and the top of the December
// 2026 all-winners report's screening summary. Nothing here edits the
// repository's examples: every change, including using the ranking-only proposal as the weight
// uncertainty, happens in the temporary store, which is deleted afterwards.
import { chromium } from "../frontend/node_modules/playwright-core/index.mjs";
import { spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const argument = (name, fallback) => {
  const at = process.argv.indexOf(name);
  return at > 0 ? process.argv[at + 1] : fallback;
};
const OUT = resolve(REPO, argument("--out", "docs/images/readme"));
const PYTHON = argument(
  "--python",
  process.env.MCDA_PYTHON ??
    join(REPO, ".venv", process.platform === "win32" ? "Scripts/python.exe" : "bin/python"),
);
const PORT = Number(process.env.MCDA_CAPTURE_PORT ?? 8821);
const URL = `http://127.0.0.1:${PORT}`;
const VIEWPORT = { width: 1440, height: 900 };
const VELOCITY = /^Add to my projects: Velocity winners: early venture diligence/;
const EVIDENCE_ONLY = /^Add to my projects: Velocity winners: all-winners evidence view/;

const store = mkdtempSync(join(tmpdir(), "vf-readme-"));
const server = spawn(
  PYTHON,
  ["-m", "mcda_studio", "serve", "--store", store, "--port", String(PORT),
   "--frontend", join(REPO, "frontend", "dist")],
  { cwd: REPO, stdio: "ignore" },
);

async function waitForServer() {
  for (let i = 0; i < 120; i++) {
    try {
      if ((await fetch(`${URL}/api/health`)).ok) return;
    } catch {
      // not up yet
    }
    await new Promise((r) => setTimeout(r, 500));
  }
  throw new Error("the server did not start");
}

/** Network quiet, no busy text on screen, fonts loaded and two stable frames. */
async function settle(page) {
  await page.waitForLoadState("networkidle");
  await page
    .waitForFunction(
      () => !/Previewing|Calculating|Loading|Running…|Saving…/.test(document.body.innerText),
      null,
      { timeout: 30_000 },
    )
    .catch(() => {});
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(700);
}

async function addExample(page, name) {
  await page.goto(URL);
  await settle(page);
  await page.getByRole("button", { name: "Examples…" }).click();
  const history = page.locator("details.example-history").last(); // the older examples; the readings of a case are folded above
  await history.waitFor(); // the examples load after the dialog opens
  if (await history.count() && !(await history.getAttribute("open") !== null)) await history.locator("summary").click();
  await page.getByRole("button", { name }).click();
  await page.waitForURL(/#\/p\//);
  await settle(page);
  return page.url();
}

async function openTab(page, name) {
  await page.getByRole("tab", { name, exact: true }).first().click();
  await settle(page);
}

/** The sampled decision confidence arrives after the ranking; wait for its summary line. */
async function waitForDecisionConfidence(page) {
  await page.getByText(/is first in \d+% of draws|share first place\./).first().waitFor({ timeout: 120_000 });
  await settle(page);
}

/** Scroll an element to the top of its scrolling panel. */
async function bringToTop(locator) {
  await locator.first().evaluate((el) => el.scrollIntoView({ block: "start" }));
  await locator.first().page().waitForTimeout(400);
}

async function shot(page, file, clip) {
  // Keep the model-checks panel closed so no raw error IDs show.
  const hide = page.getByText("Hide details", { exact: true });
  if (await hide.count()) {
    await hide.first().click();
    await page.waitForTimeout(300);
  }
  const path = join(OUT, file);
  await page.screenshot({ path, type: "jpeg", quality: 82, ...(clip ? { clip } : {}) });
  console.log(`saved ${path}`);
}

await waitForServer();
mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({
  ...(process.env.MCDA_CHROMIUM ? { executablePath: process.env.MCDA_CHROMIUM } : {}),
});
const errors = [];
try {
  const page = await browser.newPage({ viewport: VIEWPORT, colorScheme: "light" });
  page.on("pageerror", (error) => errors.push(error.message));

  const velocity = await addExample(page, VELOCITY);
  const evidenceOnly = await addExample(page, EVIDENCE_ONLY);

  // 1 · Projects: both Velocity projects.
  await page.goto(URL);
  await settle(page);
  await shot(page, "step-01-projects.jpg");

  // 2 · Model: the criteria outline with one criterion's written rungs.
  await page.goto(velocity);
  await settle(page);
  await openTab(page, "Model");
  await page.getByRole("button", { name: "Outline", exact: true }).click();
  await page.locator(".tree-name", { hasText: /^Solution viability and readiness$/ }).first().click();
  await settle(page);
  await shot(page, "step-02-model.jpg");

  // 3 · Evidence: the Velocity dossier, one venture's claims open.
  await openTab(page, "Evidence");
  await page
    .getByLabel("Evidence dossier or review workspace")
    .setInputFiles(join(REPO, "examples", "velocity_100k_winners", "evidence.json"));
  await settle(page);
  const claims = page.locator("details").filter({ has: page.locator("summary", { hasText: /^Claims$/ }) });
  await claims.nth(4).locator("summary").click(); // Tango, in the project's alternative order
  await settle(page);
  await bringToTop(page.getByRole("link", { name: "Tango" }).or(page.getByText("Tango", { exact: true })));
  await shot(page, "step-03-evidence.jpg");

  // 4 · Measurements
  await openTab(page, "Measurements");
  await shot(page, "step-04-measurements.jpg");

  // 5 · Open questions
  await openTab(page, "Open Questions");
  await shot(page, "step-05-open-questions.jpg");

  // 6 · Evidence-only view: what was kept.
  await page.goto(evidenceOnly);
  await settle(page);
  await openTab(page, "Model");
  await page.getByRole("button", { name: "Outline", exact: true }).click();
  await page.getByText("Edit project settings", { exact: true }).click();
  await settle(page);
  await page.evaluate(() => document.activeElement?.blur());
  // Show the whole description, which names the winner that is not ranked yet.
  await page.locator("textarea").first().evaluate((el) => {
    el.style.height = `${el.scrollHeight}px`;
  });
  await shot(page, "step-06-evidence-only.jpg");

  // 7 · Judgement: stated swing weights beside ranking-only, for the technical profile.
  await openTab(page, "Judgement");
  await page.getByRole("button", { name: /Compare decision confidence/ }).first().click();
  await settle(page);
  await bringToTop(page.getByText("What each proposal does to the decision", { exact: true }));
  // End the image above Break-even weights, so it shows the proposals alone.
  const breakEven = await page.getByText("Break-even weights", { exact: true }).first().boundingBox();
  await shot(page, "step-07-judgement.jpg", {
    x: 0, y: 0, width: VIEWPORT.width, height: Math.min(VIEWPORT.height, Math.floor(breakEven.y) - 12),
  });

  // Use the ranking-only proposal as the weight uncertainty (temporary store only).
  await page.getByRole("button", { name: "Use as the weight uncertainty" }).first().click();
  await settle(page);
  const save = page.getByRole("button", { name: "Save", exact: true });
  if (await save.isEnabled()) {
    await save.click();
    await settle(page);
  }

  // 8 · Results: ranks, ties and closest change.
  await openTab(page, "Results");
  await waitForDecisionConfidence(page);
  await shot(page, "step-08-results.jpg");

  // 9 · Decision confidence under ranking-only weights.
  await bringToTop(page.getByText(/^Decision confidence/).first());
  await shot(page, "step-09-decision-confidence.jpg");

  // 10 · Report, and Case 5's report preview in the style of cases 1–3.
  const caseDir = join(REPO, "cases", "5-velocity-100k-winners");
  const report = pathToFileURL(join(caseDir, "screening-report.html")).href;
  await page.goto(pathToFileURL(join(caseDir, "evidence-only-report.html")).href);
  await settle(page);
  await shot(page, "step-10-report.jpg");
  // Award day vs December 2026: the December all-winners report's screening summary.
  await page.goto(pathToFileURL(join(caseDir, "december-2026", "all-winners-report.html")).href);
  await settle(page);
  await bringToTop(page.getByRole("heading", { name: "Screening summary by profile" }));
  await shot(page, "december-2026-all-winners.jpg");
  await page.setViewportSize({ width: 1200, height: 900 });
  await page.goto(report);
  await settle(page);
  await page.screenshot({ path: join(REPO, "cases", "5-velocity-100k-winners", "report-preview.png") });
  console.log("saved cases/5-velocity-100k-winners/report-preview.png");
  if (errors.length) throw new Error(errors.join("\n"));
} finally {
  await browser.close();
  server.kill();
  // On Windows the killed server can hold the store briefly, so retry the removal.
  rmSync(store, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
}
