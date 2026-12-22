// Work typed in a tab but not yet applied is never lost without a question: not by another tab, by
// Present, by closing the project, or by the edit before it still being on its way to the server.
import { expect, test, type APIRequestContext, type Page } from "@playwright/test";
import { resolve } from "node:path";
import { openTab, readJson, REPO, saveState, storedFile } from "./helpers";

let counter = 0;
async function openCopy(page: Page, request: APIRequestContext, example: string, change: (p: Record<string, unknown>) => void = () => undefined) {
  counter += 1;
  const id = `unapplied-${String(Date.now())}-${String(counter)}`;
  const project = readJson(resolve(REPO, `examples/${example}/project.json`)) as Record<string, unknown>;
  change(project);
  const answer = await request.post("/api/projects/import", { data: { ...project, id, title: `Unapplied ${String(counter)}` } });
  expect(answer.status()).toBe(201);
  await page.goto(`/#/p/${id}`);
  await expect(saveState(page)).toHaveText("All changes saved");
  return id;
}
const builderView = (page: Page) => page.getByRole("button", { name: "Builder view", exact: true }).click();
async function addAlternative(page: Page) {
  await page.getByLabel("New alternative name").fill("Newco");
  await page.keyboard.press("Enter");
  await expect(page.getByLabel("Name of alternative Newco")).toBeVisible();
}
const chooseMethod = (page: Page, method: string) => page.getByLabel("Method", { exact: true }).selectOption(method);

test("unapplied classes survive another tab and Present, and closing asks first", async ({ page, request }) => {
  const id = await openCopy(page, request, "nz_venture_screening");
  await builderView(page);
  await openTab(page, "Classes");
  const name = page.getByLabel("Class 1 name");
  await name.fill("Typed, not applied");
  await expect(saveState(page)).toHaveText("● Not applied yet: Classes");
  await openTab(page, "Results");
  await expect(saveState(page)).toHaveText("● Not applied yet: Classes");
  await openTab(page, "Classes");
  await expect(name).toHaveValue("Typed, not applied");

  await openTab(page, "Model");
  await page.getByRole("button", { name: "Present", exact: true }).click();
  await page.getByRole("button", { name: "Exit presentation" }).click();
  await page.getByRole("button", { name: "← Projects" }).click();
  const question = page.getByRole("dialog", { name: "Unsaved changes" });
  await question.getByRole("button", { name: "Save and leave" }).click();
  // Nothing was saved behind the user's back: the tab with the unapplied work opens instead.
  await expect(name).toHaveValue("Typed, not applied");
  await page.getByRole("button", { name: "Apply classes" }).click();
  await expect(saveState(page)).toHaveText("● Unsaved changes");
  await page.getByRole("button", { name: "← Projects" }).click();
  await question.getByRole("button", { name: "Save and leave" }).click();
  await expect(page.getByRole("heading", { name: "Projects", exact: true })).toBeVisible();
  expect((await storedFile(request, id)).toString()).toContain("Typed, not applied");
});

test("looking at every draft tab leaves nothing unapplied", async ({ page, request }) => {
  await openCopy(page, request, "supplier_selection");
  await builderView(page);
  for (const [method, tab] of [["mavt", "Requirements"], ["mavt_sorting", "Classes"], ["smaa2", "Uncertainty"],
    ["promethee2", "Outranking"], ["ahp", "Pairwise"]] as const) {
    await chooseMethod(page, method);
    await openTab(page, tab);
    await expect(page.getByRole("region", { name: tab, exact: true })).toBeVisible();
    await openTab(page, "Model");
    await expect(saveState(page)).toHaveText("All changes saved");
  }
});

test("decision text survives Present", async ({ page, request }) => {
  await openCopy(page, request, "supplier_selection");
  await builderView(page);
  await openTab(page, "Decision");
  await page.getByRole("textbox", { name: "Rationale" }).fill("Typed before presenting");
  await openTab(page, "Model");
  await page.getByRole("button", { name: "Present", exact: true }).click();
  await page.getByRole("button", { name: "Exit presentation" }).click();
  await expect(page.getByRole("button", { name: "Present", exact: true })).toBeFocused();
  await openTab(page, "Decision");
  await expect(page.getByRole("textbox", { name: "Rationale" })).toHaveValue("Typed before presenting");
});

test("judgement: a typed date is stored whole, and Tab keeps the next reason", async ({ page, request }) => {
  const id = await openCopy(page, request, "nz_venture_screening");
  await page.route("**/api/edit", async route => {
    await new Promise(done => setTimeout(done, 300));
    await route.continue();
  });
  await builderView(page);
  await openTab(page, "Judgement");
  const date = page.getByLabel("Elicited on");
  await date.click({ position: { x: 12, y: 10 } });
  await page.keyboard.press("Home");
  await page.keyboard.type("11112026"); // the same day whichever part comes first
  await page.keyboard.press("Enter");
  await expect(date).toHaveValue("2026-11-11");

  const reasons = page.getByLabel(/^Reason for /);
  await reasons.nth(0).fill("first reason");
  await page.keyboard.press("Tab");
  await page.keyboard.type("second ", { delay: 40 });
  await page.waitForTimeout(700); // the first edit and its check have both answered
  await page.keyboard.type("reason", { delay: 40 });
  await page.keyboard.press("Tab");
  await expect(reasons.nth(0)).toHaveValue("first reason");
  await expect(reasons.nth(1)).toHaveValue("second reason");
  await expect(saveState(page)).toHaveText("● Unsaved changes");
  await page.waitForTimeout(700);
  await page.getByRole("button", { name: "Save", exact: true }).click();
  await expect(saveState(page)).toHaveText("All changes saved");
  const stored = (await storedFile(request, id)).toString();
  expect(stored).toContain("2026-11-11");
  expect(stored).toContain("first reason");
  expect(stored).toContain("second reason");
});

test("uncertainty applies to the group it names after an undo that changes the tree", async ({ page, request }) => {
  await openCopy(page, request, "supplier_selection");
  await builderView(page);
  await chooseMethod(page, "smaa2");
  await openTab(page, "Uncertainty");
  const groups = () => page.getByRole("region", { name: "Uncertainty" }).locator("fieldset > legend").allTextContents();
  const before = await groups();
  expect(before).toContain("Cost");
  await openTab(page, "Model");
  await page.getByRole("button", { name: "Outline", exact: true }).click();
  await page.getByRole("treeitem", { name: /Logistics cost/ }).click();
  await page.keyboard.press("Delete");
  await page.getByRole("dialog").getByRole("button", { name: /^(Remove|Delete)/ }).click();
  await expect(saveState(page)).toHaveText("● Unsaved changes");
  await openTab(page, "Uncertainty");
  expect(await groups()).not.toContain("Cost");
  await page.getByRole("button", { name: "Undo" }).click();
  await expect.poll(groups).toEqual(before);
  await page.getByLabel("Weight uncertainty under Cost").selectOption("unknown");
  await expect(page.getByLabel("Hold Logistics cost at the profile’s weight")).toBeVisible();
});

test("an incomplete requirement says what is missing", async ({ page, request }) => {
  await openCopy(page, request, "supplier_selection");
  await builderView(page);
  await openTab(page, "Requirements");
  await page.getByRole("button", { name: "Add requirement" }).click();
  await expect(page.getByLabel("Requirement problems")).toContainText("a bound needs a minimum, a maximum or both");
});

test("pairwise answers stay with their pair when an alternative is added or removed", async ({ page, request }) => {
  await openCopy(page, request, "supplier_selection");
  await builderView(page);
  await chooseMethod(page, "ahp");
  await openTab(page, "Pairwise");
  const answers = page.locator('[data-matrix="alternatives:unit_price"] select');
  await answers.nth(2).selectOption({ index: 3 }); // the first alternative against the last one
  const answer = await answers.nth(2).evaluate((s: HTMLSelectElement) => ({ label: s.getAttribute("aria-label") ?? "", value: s.value }));
  await openTab(page, "Alternatives");
  await addAlternative(page);
  await expect(saveState(page)).toHaveText("● Unsaved changes; not applied yet: Pairwise");
  await openTab(page, "Pairwise");
  const same = page.locator('[data-matrix="alternatives:unit_price"]').getByLabel(answer.label, { exact: true });
  await expect(same).toHaveValue(answer.value);
  await openTab(page, "Alternatives");
  await page.getByRole("button", { name: "Remove Brightline Supply" }).click(); // stands between the two
  await page.getByRole("dialog").getByRole("button", { name: /^(Remove|Delete)/ }).click();
  await openTab(page, "Pairwise");
  await expect(same).toHaveValue(answer.value);
});

test("a stored date and a typed reason are saved by Ctrl+S while the field has focus", async ({ page, request }) => {
  const id = await openCopy(page, request, "nz_venture_screening");
  await builderView(page);
  await openTab(page, "Judgement");
  await page.getByLabel("Elicited on").fill("2026-11-11");
  await page.keyboard.press("Control+s");
  await expect(saveState(page)).toHaveText("All changes saved");
  await expect.poll(async () => (await storedFile(request, id)).toString()).toContain("2026-11-11");
  await page.getByLabel(/^Reason for /).first().fill("typed, then Ctrl+S");
  await page.keyboard.press("Control+s");
  await expect.poll(async () => (await storedFile(request, id)).toString()).toContain("typed, then Ctrl+S");
});

test("after a conflict, a separate copy waits for work that is not applied", async ({ page, request }) => {
  const id = await openCopy(page, request, "nz_venture_screening");
  await builderView(page);
  await openTab(page, "Alternatives");
  await addAlternative(page);
  await openTab(page, "Classes");
  await page.getByLabel("Class 1 name").fill("Typed, not applied");
  const stored = JSON.parse((await storedFile(request, id)).toString()) as Record<string, unknown>;
  expect((await request.put(`/api/projects/${id}`, { data: { ...stored, title: "Changed elsewhere" } })).ok()).toBe(true);
  await page.keyboard.press("Control+s");
  const conflict = page.getByRole("dialog", { name: "This project was changed elsewhere" });
  await expect(conflict).toContainText("A copy cannot hold what is not applied yet: Classes.");
  await conflict.getByRole("button", { name: "Apply or cancel Classes first" }).click();
  await expect(page.getByLabel("Class 1 name")).toHaveValue("Typed, not applied");
});

test("an uncertainty draft follows a removed alternative", async ({ page, request }) => {
  await openCopy(page, request, "supplier_selection");
  await builderView(page);
  await chooseMethod(page, "smaa2");
  await openTab(page, "Uncertainty");
  await page.getByLabel("Weight uncertainty under Top level").selectOption("unknown");
  await openTab(page, "Alternatives");
  await page.getByRole("button", { name: "Remove Apex Components" }).click();
  await page.getByRole("dialog").getByRole("button", { name: /^(Remove|Delete)/ }).click();
  await openTab(page, "Uncertainty");
  await expect(page.getByLabel("Weight uncertainty under Top level")).toHaveValue("unknown");
  const shown = await page.getByLabel("New uncertain alternative").evaluate((s: HTMLSelectElement) => s.selectedOptions[0]?.text ?? "");
  await page.getByRole("button", { name: "Add distribution", exact: true }).click();
  await expect(page.getByRole("table", { name: "Uncertain measurements" }).getByRole("rowheader").last()).toContainText(shown);
});
