// Regenerates the README's Case 2 screenshots from the real application. Not run in CI.
//
//   node scripts/capture_case2_screens.mjs [--out docs/images/readme] [--python .venv/bin/python]
//
// Opens the bundled Venture screening study (Case 2) from the start page in a throw-away project
// folder and saves four screens at 1440x900: the Analyst summary, decision confidence, the
// leader's company drawer and Open Questions. Nothing in the repository's examples is edited.
// The rest of this header comes from capture_readme_screens.mjs:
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
const PORT = Number(process.env.MCDA_CAPTURE_PORT ?? 8822);
const URL = `http://127.0.0.1:${PORT}`;
const VIEWPORT = { width: 1440, height: 900 };
const VELOCITY = /^Add Velocity winners: early venture diligence/;
const EVIDENCE_ONLY = /^Add Velocity winners: all-winners evidence view/;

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
  const history = page.locator("details.example-history");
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
  await page.goto(URL);
  await settle(page);
  await page.locator(".starter-card").filter({ hasText: /^Venture screening$|Eight real NZ startups/ }).first().click();
  // Since 16 December 2026 the Case 2 start card opens the worked example directly; older builds
  // show the starter gallery first.
  const worked = page.getByRole("button", { name: "Open worked example — Venture screening", exact: true });
  await Promise.race([page.waitForURL(/#\/p\//), worked.waitFor()]);
  if (!/#\/p\//.test(page.url())) await worked.click();
  await page.waitForURL(/#\/p\//);
  await page.getByLabel("Partner weighting", { exact: true }).selectOption("technical_ip");
  await waitForDecisionConfidence(page);

  // 1 · The Analyst summary: rank ranges, classes, mandate and closest change.
  await shot(page, "case2-summary.jpg");

  // 2 · Decision confidence from the same draws.
  await bringToTop(page.getByRole("table", { name: "Decision confidence", exact: true }));
  await settle(page);
  await shot(page, "case2-confidence.jpg");

  // 3 · The leader's drawer: contributions and its closest change.
  await page.getByRole("table", { name: "Screening summary" }).getByText("Upstock", { exact: true }).click();
  await page.getByRole("dialog").getByRole("heading", { name: "All scored contributions" }).waitFor();
  await settle(page);
  await shot(page, "case2-drawer.jpg");
  await page.keyboard.press("Escape");
  await settle(page);

  // 4 · Open Questions: what to check next, never a score.
  await openTab(page, "Open Questions");
  await settle(page);
  await shot(page, "case2-open-questions.jpg");
  if (errors.length) throw new Error(errors.join("\n"));
} finally {
  await browser.close();
  server.kill();
  // On Windows the killed server can hold the store briefly, so retry the removal.
  rmSync(store, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
}
