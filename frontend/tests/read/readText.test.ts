import { describe, expect, it } from "vitest";
import type { AlternativeReading, Project, ScreeningBoundsRow, ScreeningSummaryRow } from "../../src/api/types";
import { CASE_READINGS, CLASS_TEXT, wordsFor } from "../../src/productRead";
import { changeSentence, classMarks, closeGroups, companyName, missingSentence, settledSentence, missedText, outOf100, placeRange, questionText, reruns, shortlistSentence, tenths } from "../../src/components/read/readText";
import study from "../../../examples/nz_venture_screening/project.json";
import velocity from "../../../examples/velocity_100k_winners_analyst_2026/project.json";

const monitor = { lower: .4, upper: .6 }, first = { lower: .6, upper: null }, notNow = { lower: null, upper: .4 };
const project = study as unknown as Project;
const row = (id: string, rank: number, more: Partial<ScreeningSummaryRow> = {}) => ({ alternative_id: id, name: id, rank, value: .5, ...more }) as ScreeningSummaryRow;

describe("a number out of 100", () => {
  it.each([
    [.6616, first, "66"], [.575, monitor, "58"], [.5346, monitor, "53"], [0, notNow, "0"], [1, first, "100"], [.004, notNow, "< 1"],
  ] as const)("shows %f as a whole number", (value, limits, shown) => expect(outOf100(value, limits)).toBe(shown));
  it.each([
    [.5991, monitor, "59.9"], [.5951, monitor, "59.5"], [.3999, notNow, "39.9"], [.59999, monitor, "59.9"], [.6, first, "60"],
  ] as const)("never carries %f over its class boundary", (value, limits, shown) => expect(outOf100(value, limits)).toBe(shown));
  it("keeps a boundary that is not a whole number", () => {
    expect(outOf100(.6041, { lower: .604, upper: null })).toBe("60.4"); // 60 would read as below it
    expect(outOf100(.6039, { lower: null, upper: .604 })).toBe("60");
  });
});

it("shows points to one decimal in Workings, on their own side of a class boundary", () => {
  expect([.6616, .0577, 1, 0, .0004].map(v => tenths(v))).toEqual(["66.2", "5.8", "100.0", "0.0", "< 0.1"]);
  expect(tenths(.5991, monitor)).toBe("59.9"); expect(tenths(.59999, monitor)).toBe("59.9"); expect(tenths(.6, first)).toBe("60.0");
});

it("counts re-runs without rounding a possible outcome to none or all", () => {
  expect([0, .0004, .4078, .972, .9999, 1].map(reruns)).toEqual(["0", "fewer than 1", "41", "97", "more than 99", "100"]);
  expect(placeRange(2, 6, .8)).toBe("Between 2nd and 6th place in at least 80 of 100 re-runs.");
  expect(placeRange(1, 1, .8)).toBe("1st place in at least 80 of 100 re-runs."); expect(placeRange(11, 13, .8)).toContain("11th and 13th");
});

describe("the shortlist sentence", () => {
  const rows = ["a", "b", "c", "d"].map((id, i) => row(id, i + 1)), name = (id: string) => id.toUpperCase();
  it.each([
    [[["a"], ["b", "c", "d"]], "A comes first. The next three are too close to call."],
    [[["a"], ["b"], ["c", "d"]], "A comes first. B is next."],
    [[["a", "b"], ["c", "d"]], "A and B are too close to call for first place. The next two are too close to call."],
    [[["a", "b", "c", "d"]], "All four are too close to call."],
  ])("says what the groups say: %j", (groups, sentence) => expect(shortlistSentence(rows, groups, name)).toBe(sentence));
  it("falls back to the ranks, where only an exact tie is known", () => {
    expect(shortlistSentence(rows, null, name)).toBe("A comes first. B is next.");
    expect(shortlistSentence([row("a", 1), row("b", 1), row("c", 3)], null, name)).toBe("A and B are too close to call for first place. C is next.");
    expect(shortlistSentence([row("a", 1)], null, name)).toBe("A comes first."); expect(shortlistSentence([], null, name)).toBe("There are no companies yet.");
  });
});

describe("companies that show one number", () => {
  const rows = ["a", "b", "c", "d"].map((id, i) => row(id, i + 1)), shown: Record<string, string> = { a: "68", b: "68", c: "50", d: "40" };
  it("are too close to call, whatever the groups say", () => {
    expect(closeGroups(rows, null, id => shown[id] ?? "")).toEqual([["a", "b"], ["c"], ["d"]]);
    expect(closeGroups(rows, [["a"], ["b", "c"], ["d"]], id => shown[id] ?? "")).toEqual([["a", "b", "c"], ["d"]]);
    expect(closeGroups(rows, [["a", "c"], ["b"], ["d"]], id => shown[id] ?? "")).toEqual([["a", "b", "c"], ["d"]]);
  });
  it("joins two groups that a third links", () =>
    expect(closeGroups(rows, [["a"], ["c"], ["b", "d"]], id => ({ a: "1", b: "1", c: "2", d: "2" })[id] ?? "")).toEqual([["a", "b", "c", "d"]]));
  it("says both for two", () => expect(shortlistSentence(rows.slice(0, 2), [["a", "b"]], id => id)).toBe("Both are too close to call."));
});

describe("while ratings are unknown", () => {
  const bounds = (above: Record<string, string[]>) => Object.entries(above).map(([alternative_id, list]) => ({ alternative_id, above: list })) as unknown as ScreeningBoundsRow[];
  const say = (above: Record<string, string[]>, id: string) => settledSentence(project, bounds(above), id);
  it("says what holds either way", () => {
    expect(say({ upstock: ["wych"], wych: [], hnry: [] }, "upstock")).toBe("Whatever the unknowns turn out to be, it scores above Wych. The rest could go either way.");
    expect(say({ upstock: ["wych"], wych: [] }, "wych")).toBe("Whatever the unknowns turn out to be, it scores below Upstock.");
    expect(say({ upstock: ["wych"], wych: ["hnry"], hnry: [] }, "wych")).toBe("Whatever the unknowns turn out to be, it scores above Hnry, and below Upstock.");
    expect(say({ upstock: [], wych: [] }, "wych")).toBe("The unknown ratings could still put it above or below any of the others.");
    expect(say({ upstock: [] }, "upstock")).toBe("There is no other company to compare it with.");
  });
  it("says what knowing them would do", () => {
    const reading = { ratings: [{ criterion_id: "partnerships" }] } as unknown as AlternativeReading;
    expect(missingSentence(project, reading, ["partnerships", "stage"])).toBe("Rating “Partnerships” would give one number instead of a range.");
    expect(missingSentence(project, reading, ["stage"])).toBe("“Funding stage” is still unknown. That carries no points, but the order waits for it.");
    expect(missingSentence(project, reading, [])).toBe("Its own ratings are all known. The order waits for the other companies.");
  });
});

describe("one sentence on what would change the call", () => {
  const change = (fragility: object) => changeSentence(project, row("wellumio", 2, { fragility } as Partial<ScreeningSummaryRow>));
  const base = { status: "change", criterion_id: "partnerships", criterion_name: "x", tied_with: [] };
  it("names the weight, the size and the move", () => {
    expect(change({ ...base, kind: "rank", direction: "lower", weight_change: .0168, other_alternative_id: "hectre" })).toBe("It would swap places with Hectre if “Partnerships” carried 2 fewer of the 100 points.");
    expect(change({ ...base, kind: "class", direction: "raise", weight_change: .001, class_after_id: "prioritise_for_diligence" })).toBe("It would move to “Look first” if “Partnerships” carried slightly more of the 100 points.");
  });
  it("says so when there is none", () => {
    expect(change({ status: "none", tied_with: [] })).toBe("No single change of weight would move it.");
    expect(change({ status: "tied", tied_with: ["wych"] })).toBe("It is level with Wych now, so any change could move it.");
  });
});

describe("product words", () => {
  it.each([["study", study], ["velocity", velocity]] as const)("cover every company, rating, must-have and partner of the %s example", (_, source) => {
    const words = wordsFor(source.id), parents = new Set(source.criteria.map(c => c.parent_id));
    expect(Object.keys(words.companies).sort()).toEqual(source.alternatives.map(a => a.id).sort());
    expect(Object.keys(words.ratings).sort()).toEqual(source.criteria.filter(c => !parents.has(c.id)).map(c => c.id).sort());
    expect(Object.keys(words.mustHaves).sort()).toEqual(("requirements" in source ? source.requirements : []).map(r => r.id).sort());
    expect(Object.keys(words.partners).sort()).toEqual(source.weight_profiles.map(p => p.id).sort());
    for (const { question } of Object.values(words.ratings)) expect(question).toMatch(/^[A-Z][^_[\]]*\?$/);
  });
  it("fall back to the project's own names", () => {
    const own = { ...project, id: "a-copy" };
    expect(companyName(own, "captivate")).toBe("Captivate Technology"); expect(companyName(project, "captivate")).toBe("Captivate");
    expect(questionText(own, { criterion_id: "defensibility", basis: "rank" })).toBe("What supports the rating for “Differentiation and defensibility”?");
    expect(questionText(project, { criterion_id: "defensibility", basis: "rank" })).toBe("What stops a rival copying it?");
    expect(missedText(own, ["stage_at_most_series_a"])).toBe("misses the must-have “Stage at most Series A”"); expect(missedText(project, [])).toBeNull();
  });
  it("name classes plainly, lowest first with their stated limits", () => {
    expect(classMarks(project)).toEqual([{ id: "not_now", name: "Not now", lower: null, upper: .4 }, { id: "monitor", name: "Monitor", lower: .4, upper: .6 }, { id: "prioritise_for_diligence", name: CLASS_TEXT.prioritise_for_diligence, lower: .6, upper: null }]);
  });
  it("list the case itself first among its readings", () => expect(CASE_READINGS[study.id]?.[0]?.example).toBe("nz_venture_screening"));
});
