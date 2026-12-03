// Regenerates the README tour screenshots from the real application. Not run in CI.
//
//   node scripts/capture_readme_screens.mjs [--out docs/images/readme] [--python .venv/bin/python]
//
// Starts `mcda serve` on a throw-away project folder, adds the bundled Velocity (Case 5) and
// venture screening (Case 2) examples, walks the tour and saves each screen at 1440x900 in the
// light theme. It also saves Case 5's report preview. Nothing here edits the repository's
// examples: every change happens in the temporary store, which is deleted afterwards.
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
const VELOCITY = /^Add Velocity winners/;
const CASE_2 = /^Add Venture screening: NZ startups/;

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
  await page.getByText(/is first in \d+% of draws/).first().waitFor({ timeout: 120_000 });
  await settle(page);
}

/** Scroll an element to the top of its scrolling panel. */
async function bringToTop(locator) {
  await locator.first().evaluate((el) => el.scrollIntoView({ block: "start" }));
  await locator.first().page().waitForTimeout(400);
}

async function shot(page, file) {
  const path = join(OUT, file);
  await page.screenshot({ path, type: "jpeg", quality: 82 });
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

  const case2 = await addExample(page, CASE_2);
  const velocity = await addExample(page, VELOCITY);

  // Hero: Case 2's screening summary, with decision confidence and too-close groups.
  await page.goto(case2);
  await settle(page);
  await openTab(page, "Results");
  await waitForDecisionConfidence(page);
  await shot(page, "hero-screening-summary.jpg");

  // 1 · Projects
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

  // 3 · Mandate: Case 2's requirements and the feasibility result.
  await page.goto(case2);
  await settle(page);
  await openTab(page, "Requirements");
  await bringToTop(page.getByRole("heading", { name: "Result of the draft" }));
  await shot(page, "step-03-mandate.jpg");

  // 4 · Evidence: the Velocity dossier, one venture's claims open.
  await page.goto(velocity);
  await settle(page);
  await openTab(page, "Evidence");
  await page
    .getByLabel("Evidence dossier or review workspace")
    .setInputFiles(join(REPO, "examples", "velocity_100k_winners", "evidence.json"));
  await settle(page);
  const claims = page.locator("details").filter({ has: page.locator("summary", { hasText: /^Claims$/ }) });
  await claims.nth(3).locator("summary").click();
  await settle(page);
  await bringToTop(page.getByRole("link", { name: "Scentsation" }).or(page.getByText("Scentsation", { exact: true })));
  await shot(page, "step-04-evidence.jpg");

  // 5 · Measurements
  await openTab(page, "Measurements");
  await shot(page, "step-05-measurements.jpg");

  // 6 · Judgement: Case 2's top level ranked from the swing ratings, then compared.
  await page.goto(case2);
  await settle(page);
  await openTab(page, "Judgement");
  await page.getByRole("button", { name: "Rank the top level, starting from the swing ratings" }).click();
  await settle(page);
  await page.getByRole("button", { name: "Save", exact: true }).click(); // temporary store only
  await settle(page);
  await page.getByRole("button", { name: /Compare decision confidence/ }).first().click();
  await settle(page);
  await bringToTop(page.getByText("What each proposal does to the decision", { exact: true }));
  await shot(page, "step-06-judgement.jpg");

  // 7 · Open questions
  await page.goto(velocity);
  await settle(page);
  await openTab(page, "Open Questions");
  await shot(page, "step-07-open-questions.jpg");

  // 8 · Results: the Velocity ranking is withheld while ratings are open.
  await openTab(page, "Results");
  await shot(page, "step-08-results.jpg");

  // 9 · Decision confidence on Case 2.
  await page.goto(case2);
  await settle(page);
  await openTab(page, "Results");
  await waitForDecisionConfidence(page);
  await bringToTop(page.getByText(/^Decision confidence/).first());
  await shot(page, "step-09-decision-confidence.jpg");

  // 10 · Report, and Case 5's report preview in the style of cases 1–3.
  const report = pathToFileURL(join(REPO, "cases", "5-velocity-100k-winners", "screening-report.html")).href;
  await page.goto(report);
  await settle(page);
  await shot(page, "step-10-report.jpg");
  await page.setViewportSize({ width: 1200, height: 900 });
  await page.goto(report);
  await settle(page);
  await page.screenshot({ path: join(REPO, "cases", "5-velocity-100k-winners", "report-preview.png") });
  console.log("saved cases/5-velocity-100k-winners/report-preview.png");
  if (errors.length) throw new Error(errors.join("\n"));
} finally {
  await browser.close();
  server.kill();
  rmSync(store, { recursive: true, force: true });
}
