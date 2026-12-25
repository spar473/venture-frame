import AxeBuilder from "@axe-core/playwright";
import { expect, test, type APIRequestContext, type Page } from "@playwright/test";
import type { Project } from "../src/api/types";
import { openTab, readJson, REPO, saveState, starterCard, storedFile } from "./helpers";
import { resolve } from "node:path";

// Read, the plain first layer. The first test guards what may never come back onto its pages.
const examples = ["nz_venture_screening", "velocity_100k_winners_analyst_2026"].map(name => ({ name,
  project: readJson(resolve(REPO, "examples", name, "project.json")) as Project }));
const [study, velocity] = examples as [typeof examples[number], typeof examples[number]];
const address = (project: Project, page: string, partner: string) => `/#/p/${project.id}/read${page}?partner=${partner}`;
/** Every Read page of a project, for one partner. */
const pagesOf = (project: Project) => ["", "/questions", "/decision", ...project.alternatives.map(a => `/company/${a.id}`)];

async function add(request: APIRequestContext, name: string) {
  const response = await request.post(`/api/examples/${name}/import`);
  expect([201, 409]).toContain(response.status()); // 409: another test added it to this run's store
}
async function settled(page: Page) {
  await expect(page.locator(".reader h1")).toBeVisible({ timeout: 20_000 });
  await expect(page.locator(".reader").getByRole("status")).toHaveCount(0, { timeout: 20_000 });
}
/** Everything a reader can see, with the rules it must keep. */
async function faults(page: Page): Promise<string[]> {
  return page.evaluate(() => {
    const text = document.body.innerText, words = text.split(/\s+/).filter(word => /[\p{L}\p{N}]/u.test(word)), found: string[] = [];
    if (words.length > 300) found.push(`${String(words.length)} words`);
    for (const word of ["MAVT", "SMAA", "PROMETHEE", "AHP", "draws", "heuristic", "alternative", "criterion", "criteria", "dossier", "linked rank"])
      if (text.toLowerCase().includes(word.toLowerCase())) found.push(`says “${word}”`);
    found.push(...(text.match(/\d\.\d{3,}/g) ?? []).map(n => `long decimal ${n}`));
    if (document.documentElement.scrollWidth > window.innerWidth) found.push("scrolls sideways");
    for (const element of document.querySelectorAll("input[type=file], details"))
      if (element.closest(".reader") || element.getClientRects().length > 0) found.push(`has a ${element.tagName.toLowerCase()}`);
    return found;
  });
}

for (const { name, project } of examples) {
  test(`every Read page of ${name} stays plain and short`, async ({ page, request }) => {
    test.setTimeout(240_000); await page.setViewportSize({ width: 390, height: 844 }); await add(request, name);
    const wrong: string[] = [];
    for (const partner of project.weight_profiles) for (const path of pagesOf(project)) {
      await page.goto(address(project, path, partner.id)); await settled(page);
      wrong.push(...(await faults(page)).map(fault => `${partner.id}${path}: ${fault}`));
      expect((await page.locator(".reader").innerText()).match(/not a chance of success/g), path).toHaveLength(1);
    }
    expect(wrong).toEqual([]);
  });
}

test("the guard sees what it is meant to stop", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.setContent(`<div class="reader"><p>${"word ".repeat(301)} SMAA draws 0.6616 linked rank Alternatives</p><details><summary>More</summary></details><input type="file"><div style="width:600px">wide</div></div>`);
  expect(await faults(page)).toEqual(expect.arrayContaining([expect.stringMatching(/^3\d\d words$/), "says “SMAA”", "says “draws”", "says “alternative”", "says “linked rank”", "long decimal 0.6616", "scrolls sideways", "has a details", "has a input"]));
});

test("a start-page example opens in Read on its shortlist", async ({ page }) => {
  await page.goto("/"); await starterCard(page, "Venture screening").click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Upstock comes first. The next six are too close to call.");
  const rows = page.getByRole("group", { name: "Shortlist" }).getByRole("link");
  await expect(rows).toHaveText([/^Upstock\s*66$/, /^Wellumio\s*58$/, /^Hectre\s*56$/, /^Wych\s*53$/, /^Captivate\s*53$/, /^Scentian Bio\s*53$/, /^Hnry\s*past this fund's stage limit\s*47$/, /^Kea Aerospace\s*37$/]);
  await expect(page.locator(".position-dot")).toHaveCount(8); await expect(page.locator(".position-dot.hollow")).toHaveCount(1);
  await expect(rows.filter({ has: page.locator(".hollow") })).toContainText("Hnry");
  await expect(page.locator(".position-close").getByRole("link")).toHaveCount(6);
  // The last choice is still remembered for the session.
  await page.getByRole("link", { name: "Edit the model" }).click();
  await expect(page.getByRole("button", { name: "Edit", exact: true })).toHaveAttribute("aria-pressed", "true");
  await page.goto(`/#/p/${study.project.id}`); await page.reload();
  await expect(page.getByRole("button", { name: "Edit", exact: true })).toHaveAttribute("aria-pressed", "true");
});

test("a number that would round over a class boundary keeps one decimal", async ({ page, request }) => {
  await add(request, study.name); await page.goto(address(study.project, "", "commercial_traction"));
  // 59.91 is below the 60 of “Look first”, so it may not read as 60.
  await expect(page.getByRole("group", { name: "Shortlist" }).getByRole("link", { name: /^Hectre/ })).toHaveText(/^Hectre\s*59\.9$/);
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Upstock comes first. The next six are too close to call.");
});

test("unknown ratings give ranges and no order", async ({ page, request }) => {
  await add(request, velocity.name); await page.goto(address(velocity.project, "", "generalist")); await settled(page);
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("No order yet: 12 of 54 ratings are unknown.");
  const rows = page.getByRole("group", { name: "Shortlist" }).getByRole("link");
  await expect(rows).toHaveCount(6); await expect(rows.first()).toHaveText(/^Breast MRI reports\s*2 unknown\s*44 to 59$/);
  await expect(page.locator(".position-range")).toHaveCount(6); await expect(page.locator(".position-dot")).toHaveCount(0);
  await rows.filter({ hasText: "NextPlay" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("NextPlay");
  await expect(page.locator(".position-dot")).toHaveCount(0);
  await expect(page.locator(".reader")).toContainText("it scores above Scentsation and Tango");
  await expect(page.getByRole("list").filter({ hasText: "What does one sale cost" })).toBeVisible();
  await expect(page.locator(".reader")).not.toContainText(/\b(1st|2nd|3rd|comes first|too close to call)\b/);
});

test("a company page answers its questions in order", async ({ page, request }) => {
  await add(request, study.name); await page.goto(address(study.project, "/company/upstock", "technical_ip")); await settled(page);
  await expect(page.getByRole("heading", { level: 2 })).toHaveText(["Where it stands", "How firm is first place?", "What the ratings rest on", "What to ask first", "What would change the call"]);
  await expect(page.locator(".read-firm b")).toHaveText(["97", "79", "41"], { timeout: 20_000 });
  await expect(page.locator(".evidence-key li")).toHaveText([/Independent source\s*4/, /Company says so\s*4/, /Judgement\s*8/]);
  await expect(page.locator(".read-questions li")).toHaveText(["What can customers use today?", "What stops a rival copying it?", "Who else sells this, and how well funded are they?"]);
  await expect(page.locator(".reader")).toContainText("It would move to “Monitor” if “Need for it” carried 9 more of the 100 points.");
  await expect(page.locator('.position-row[aria-current="true"]')).toHaveText(/^Upstock\s*66$/);
  await page.getByRole("button", { name: "Commercial partner" }).click();
  await expect(page.locator(".read-firm b")).toHaveText(["98", "86", "81"], { timeout: 20_000 });
  await page.getByRole("link", { name: /^Wellumio/ }).click(); await settled(page);
  await expect(page.getByRole("button", { name: "Commercial partner" })).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByRole("heading", { level: 2, name: "How firm is that?" })).toBeVisible();
  await expect(page.locator(".reader")).toContainText(/Between \dth and \dth place|Between \d\w\w and \d\w\w place/);
});

test("the questions for the whole shortlist fit one page, at most three each", async ({ page, request }) => {
  for (const { name } of examples) await add(request, name);
  await page.goto(address(study.project, "", "technical_ip")); await settled(page);
  await page.getByRole("link", { name: "Questions", exact: true }).click(); await settled(page);
  const companies = page.locator(".read-asks > li");
  await expect(companies.locator("h2")).toHaveText(["Upstock", "Wellumio", "Hectre", "Wych", "Captivate", "Scentian Bio", "Hnry", "Kea Aerospace"]);
  await expect(companies.first().locator("ol li")).toHaveText(["What can customers use today?", "What stops a rival copying it?", "Who else sells this, and how well funded are they?"]);
  const ids = [study, velocity].flatMap(({ project }) => [...project.criteria, ...project.alternatives].map(x => x.id)).filter(id => /[_-]/.test(id));
  const plain = async () => { for (const company of await companies.all()) expect(await company.locator("ol li").count()).toBeLessThanOrEqual(3);
    for (const question of await page.locator(".read-asks ol li").allTextContents()) { expect(question).toMatch(/^[A-Z][^_[\]]*\?$/); expect(ids.filter(id => question.includes(id))).toEqual([]); } };
  await plain();
  // The same questions, under the same partner, as on the company's own page.
  await page.getByRole("button", { name: "Commercial partner" }).click(); await settled(page);
  const asked = await companies.filter({ hasText: "Hectre" }).locator("ol li").allTextContents();
  await page.getByRole("link", { name: "Hectre", exact: true }).click(); await settled(page);
  await expect(page.locator(".read-questions li")).toHaveText(asked);
  await page.goto(address(velocity.project, "/questions", "generalist")); await settled(page);
  await expect(page.locator(".reader")).toContainText("Companies are not ranked."); await expect(companies).toHaveCount(6); await plain();
  await page.getByRole("link", { name: "See every open question" }).click();
  await expect(page.getByRole("tab", { name: "Open Questions", exact: true })).toHaveAttribute("aria-selected", "true");
  await page.getByRole("button", { name: "← Back to the questions" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("What to ask each company first");
});

test("the main case shows the decision that came with it, and one of your own replaces it", async ({ page, request }) => {
  await add(request, study.name); const before = await storedFile(request, study.project.id);
  await page.goto(address(study.project, "", "technical_ip")); await settled(page);
  await page.getByRole("link", { name: "Decision", exact: true }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Upstock was chosen for due diligence" })).toBeFocused({ timeout: 20_000 });
  await expect(page.locator(".reader")).toContainText("Decided on 4 November 2026 by Hypothetical fund partner (illustrative).");
  await expect(page.locator(".reader")).toContainText("This record came with the example. It is not one of yours.");
  await expect(page.getByText("An illustration, not a real decision or investment advice.")).toHaveCount(1);
  await page.getByRole("link", { name: "Read the reasons in the full record" }).click();
  await expect(page.getByRole("tab", { name: "Decision", exact: true })).toHaveAttribute("aria-selected", "true");
  const opened = page.getByRole("region", { name: "Opened decision record" });
  await expect(opened).toContainText("This record came with the example."); await expect(opened).toContainText("Verified in Python");
  await expect(saveState(page)).toHaveText("All changes saved");
  // The same record opened as a file of your own is no longer called the example's.
  await page.getByLabel("Decision record file").setInputFiles(resolve(REPO, "examples", study.name, "decision.json"));
  await expect(opened).toBeVisible({ timeout: 30_000 }); await expect(opened).not.toContainText("came with the example");
  await page.getByRole("button", { name: "← Back to the decision" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Upstock was chosen for due diligence");
  await expect(page.locator(".reader")).not.toContainText("came with the example"); expect(await faults(page)).toEqual([]);
  await expect(page.locator(".reader")).not.toContainText("The model has changed since");
  await page.getByRole("link", { name: "Edit the model" }).click(); await openTab(page, "Alternatives");
  const field = page.getByLabel("Name of alternative Hnry"); await field.fill("Hnry again"); await field.press("Enter");
  await expect(saveState(page)).toHaveText("● Unsaved changes");
  await page.getByRole("button", { name: "Read", exact: true }).click(); await page.getByRole("link", { name: "Decision", exact: true }).click();
  await expect(page.locator(".reader")).toContainText("The model has changed since, so this decision rests on an earlier version of it.");
  expect((await storedFile(request, study.project.id)).equals(before)).toBe(true);
});

test("a changed copy, and a project without a record, have no decision yet", async ({ page, request }) => {
  await add(request, velocity.name); const changed = { ...study.project, title: "Changed" , id: "read-changed" };
  expect((await request.post("/api/projects/import", { data: changed })).status()).toBe(201);
  for (const [project, partner] of [[velocity.project, "generalist"], [changed, "technical_ip"]] as const) {
    await page.goto(address(project, "/decision", partner)); await settled(page);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("No decision recorded yet");
    await page.getByRole("link", { name: "Record or open a decision" }).click();
    await expect(page.getByRole("region", { name: "Decision records", exact: true })).toBeVisible();
    await expect(page.getByRole("region", { name: "Opened decision record" })).toHaveCount(0);
  }
});

test("Workings opens the reading it was asked about, and Back returns to the same company and partner", async ({ page, request }) => {
  await add(request, study.name); await page.goto(address(study.project, "/company/hectre", "commercial_traction")); await settled(page);
  for (const back of ["strip", "browser"]) {
    await page.getByRole("link", { name: "See how the 59.9 was worked out" }).click();
    const strip = page.getByRole("region", { name: "Workings", exact: true });
    await expect(strip).toContainText("You are looking behind Hectre.");
    await expect(page.getByLabel("Partner weighting", { exact: true })).toHaveValue("commercial_traction");
    await expect(page.getByRole("heading", { name: "How Hectre's 59.9 was worked out" })).toBeVisible();
    await openTab(page, "Sensitivity"); await page.getByLabel("Partner weighting", { exact: true }).selectOption("technical_ip");
    if (back === "strip") await strip.getByRole("button", { name: "← Back to Hectre" }).click(); else await page.goBack();
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("Hectre");
    await expect(page.getByRole("button", { name: "Commercial partner" })).toHaveAttribute("aria-pressed", "true");
  }
});

test("other projects read correctly: one number for two companies, and an unknown that carries no points", async ({ page, request }) => {
  await add(request, "infrastructure_procurement");
  const procurement = readJson(resolve(REPO, "examples", "infrastructure_procurement", "project.json")) as Project;
  await page.goto(`/#/p/${procurement.id}/read`); await settled(page);
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(/ and .* are too close to call for first place\./);
  await expect(page.locator(".position-close").first().getByRole("link")).toHaveCount(2);
  await page.locator(".position-row").first().click(); await settled(page);
  await expect(page.getByRole("heading", { level: 2, name: "How firm is that?" })).toBeVisible();
  // A must-have that carries no points is unknown for one company: known failures and values stay.
  const gap = { ...study.project, id: "read-gap", performances: study.project.performances.filter(p => p.alternative_id !== "captivate" || p.criterion_id !== "stage") };
  expect((await request.post("/api/projects/import", { data: gap })).status()).toBe(201);
  await page.goto(address(gap, "", "technical_ip")); await settled(page);
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("No order yet: 1 fact that carries no points is unknown.");
  await expect(page.locator(".position-dot")).toHaveCount(8); await expect(page.locator(".position-dot.hollow")).toHaveCount(1);
  await expect(page.locator(".position-row", { hasText: "Hnry" })).toContainText("misses the must-have “Stage at most Series A”");
  await page.locator(".position-row", { hasText: "Captivate" }).click(); await settled(page);
  await expect(page.locator(".reader")).toContainText("“Stage” is still unknown. That carries no points, but the order waits for it.");
});

test("coming back from Workings starts at the page's heading", async ({ page, request }) => {
  await add(request, study.name); await page.goto(address(study.project, "/company/upstock", "technical_ip")); await settled(page);
  await page.getByRole("link", { name: "See how the 66 was worked out" }).click();
  await page.getByRole("button", { name: "← Back to Upstock" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Upstock" })).toBeFocused({ timeout: 20_000 });
  await expect(page.getByRole("link", { name: /^Upstock\s*66$/ })).toHaveAccessibleDescription("Look first");
});

test("a failed re-run is not reported as a fact about the model", async ({ page, request }) => {
  await add(request, study.name); let fail = true;
  await page.route("**/screening-summary/robustness", route => fail ? route.fulfill({ status: 500, json: { error: { code: "X", message: "x" } } }) : route.continue());
  await page.goto(address(study.project, "", "technical_ip"));
  await expect(page.getByRole("alert")).toContainText("does not show which are too close to call", { timeout: 20_000 });
  await page.locator(".position-row").first().click();
  await expect(page.getByRole("alert")).toContainText("The re-runs did not finish."); await expect(page.locator(".reader")).not.toContainText("does not say what is uncertain");
  fail = false; await page.getByRole("button", { name: "Try again" }).click();
  await expect(page.locator(".read-firm b").first()).toHaveText("97", { timeout: 20_000 });
});

test("reading never asks about unsaved changes, loses them or stores anything", async ({ page, request }) => {
  const project = { ...study.project, id: "read-unsaved" };
  expect((await request.post("/api/projects/import", { data: project })).status()).toBe(201);
  const before = await storedFile(request, project.id);
  await page.goto(`/#/p/${project.id}`); await expect(page.getByRole("button", { name: "Edit", exact: true })).toHaveAttribute("aria-pressed", "true"); // own projects open where they did
  await openTab(page, "Alternatives");
  const field = page.getByLabel("Name of alternative Hnry"); await field.fill("Hnry renamed"); await field.press("Enter");
  await expect(saveState(page)).toHaveText("● Unsaved changes");
  await page.getByRole("button", { name: "Read", exact: true }).click(); await settled(page);
  await expect(page.locator(".reader")).toContainText("This shows changes that are not saved yet.");
  await page.getByRole("link", { name: /^Hnry renamed/ }).click(); await expect(page.getByRole("heading", { level: 1 })).toHaveText("Hnry renamed");
  await page.getByRole("banner").getByRole("link", { name: "Workings", exact: true }).click(); await page.goBack(); await page.goBack();
  await page.getByRole("link", { name: "Edit the model" }).click();
  await expect(page.getByRole("dialog")).toHaveCount(0); await expect(saveState(page)).toHaveText("● Unsaved changes");
  await openTab(page, "Alternatives"); await expect(page.getByLabel("Name of alternative Hnry renamed")).toBeVisible();
  expect((await storedFile(request, project.id)).equals(before)).toBe(true);
});

for (const colorScheme of ["light", "dark"] as const) {
  test(`Read passes the accessibility rules (${colorScheme})`, async ({ page, request }) => {
    await page.emulateMedia({ colorScheme }); for (const { name } of examples) await add(request, name);
    for (const { project } of examples) for (const path of pagesOf(project).slice(0, 4)) {
      await page.goto(address(project, path, project.weight_profiles[0]?.id ?? "")); await settled(page);
      const { violations } = await new AxeBuilder({ page }).analyze();
      expect(violations.map(v => `${v.id}: ${v.nodes.map(n => n.target.join(" ")).join(", ")}`), `${project.id}${path}`).toEqual([]);
    }
  });
}
