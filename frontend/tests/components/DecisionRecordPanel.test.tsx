import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { api } from "../../src/api/client";
import type { DecisionRecordInspection, DecisionRecordV2 } from "../../src/api/types";
import { DecisionRecordPanel, type DecisionState } from "../../src/components/DecisionRecordPanel";
import * as downloads from "../../src/components/results/downloads";
import { project } from "../results/fixture";

beforeEach(() => vi.useFakeTimers());
afterEach(() => { vi.restoreAllMocks(); vi.useRealTimers(); });

const record = {
  version: 2, digest: "d".repeat(64), previous_digest: null, predecessor: null, project, project_fingerprint: "fp",
  decision: { owner: "Owner", date: "2026-11-01", outcome: "selected", selected_alternative_id: "a", alternatives_considered: ["c", "a", "b"],
    rationale: "Because", configurations: [{ method: "mavt", weight_profile_id: null, scenario_id: null, parameters: {} }], unresolved_assumptions: ["Assumed"], review_triggers: [] },
  analyses: [{ configuration: { method: "mavt", weight_profile_id: null, scenario_id: null, parameters: {} }, status: "unavailable", record: null, reason: "[SMAA_MISSING] no inputs", issues: [] }],
  feasibility: { status: "no_requirements", result: null, issues: [] }, supporting_artifacts: [],
  anchors: [{ artifact_digest: "e".repeat(64), artifact_kind: "evidence_compilation", relationship: "verified_copy", anchored_to: "record_project", anchor_artifact_digest: null }],
  measurement_trace: [{ alternative_id: "a", criterion_id: "cost", value: 7, origin: "evidence", artifact_digest: "e".repeat(64), reference_id: "quote", inputs: [], original_value: 8 },
    { alternative_id: "b", criterion_id: "cost", value: 6, origin: "entered", artifact_digest: null, reference_id: null, inputs: [], original_value: null }],
  notices: [{ severity: "warning", code: "DECISION_ANALYSIS_UNAVAILABLE", message: "[SMAA_MISSING] no inputs", path: "analyses[0]" }],
} as unknown as DecisionRecordV2;
/** Python's response as text; -0.0 is what a browser parser would lose. */
const built = (r: DecisionRecordV2) => ({ record: r, text: JSON.stringify(r).replace("\"rationale\"", "\"zero\":-0.0,\"rationale\"") });
const props = () => ({ project, fingerprint: "fp", active: true, methods: [{ name: "mavt", label: "MAVT", capabilities: [], export_tables: [] }], onDirty: vi.fn() });
async function tick() { await act(async () => { await vi.advanceTimersByTimeAsync(125); }); }
function file(name: string, value: unknown) {
  const text = JSON.stringify(value);
  const f = new File([text], name);
  Object.defineProperty(f, "text", { value: () => Promise.resolve(text) });
  return f;
}
async function choose(label: string, ...files: File[]) {
  await act(async () => { fireEvent.change(screen.getByLabelText(label), { target: { files } }); await Promise.resolve(); await Promise.resolve(); });
}
function fill() {
  fireEvent.change(screen.getByLabelText("Decision owner"), { target: { value: "Owner" } });
  fireEvent.change(screen.getByLabelText("Selected alternative"), { target: { value: "a" } });
  fireEvent.change(screen.getByLabelText("Rationale"), { target: { value: "Because" } });
}
async function preview() {
  await act(async () => { fireEvent.click(screen.getByRole("button", { name: "Preview decision record" })); await Promise.resolve(); });
}

it("requires the stated decision before Python builds a record, then exports it explicitly", async () => {
  const spy = vi.spyOn(api, "previewDecision").mockResolvedValue(built(record));
  const save = vi.spyOn(downloads, "saveDownload").mockImplementation(() => undefined);
  const p = props(); render(<DecisionRecordPanel {...p}/>);
  expect(screen.getByRole("button", { name: "Preview decision record" })).toBeDisabled();
  fill();
  fireEvent.change(screen.getByLabelText("Unresolved assumptions (one per line)"), { target: { value: "Assumed\n\n second " } });
  await preview();
  const [, details, artifacts, predecessor] = spy.mock.calls[0] ?? [];
  expect(details).toMatchObject({ owner: "Owner", outcome: "selected", selected_alternative_id: "a", alternatives_considered: ["c", "a", "b"],
    unresolved_assumptions: ["Assumed", "second"], configurations: [{ method: "mavt", parameters: project.analysis.parameters }] });
  expect(artifacts).toEqual([]); expect(predecessor).toBeNull();
  const view = screen.getByLabelText("Previewed record");
  expect(view).toHaveTextContent("Selected: Same");
  expect(view).toHaveTextContent("unavailable — [SMAA_MISSING] no inputs");
  expect(screen.getByLabelText("Previewed record measurement provenance")).toHaveTextContent("claim quote");
  expect(screen.getByLabelText("Previewed record measurement provenance")).toHaveTextContent("8");
  expect(p.onDirty).toHaveBeenLastCalledWith(true);
  fireEvent.click(screen.getByRole("button", { name: "Export decision record" }));
  expect(save.mock.calls[0]?.[1]).toBe(`decision-record-${"d".repeat(12)}.json`);
  // The export is Python's own text, so -0.0 survives and the seal still verifies.
  const blob = save.mock.calls[0]?.[0] as Blob;
  expect(await blob.text()).toContain("\"zero\":-0.0");
  expect(p.onDirty).toHaveBeenLastCalledWith(false);
});

it("clears the selection when its alternative is no longer considered", () => {
  render(<DecisionRecordPanel {...props()}/>);
  fill();
  const [first] = screen.getAllByRole("checkbox", { name: "Same" }); // alternative "a", the selection
  if (!first) throw Error("checkbox missing");
  fireEvent.click(first);
  expect(screen.getByLabelText("Selected alternative")).toHaveValue("");
  expect(screen.getByRole("button", { name: "Preview decision record" })).toBeDisabled();
});

it("keeps the draft but renders no controls while another tab is open", () => {
  const p = props(); const view = render(<DecisionRecordPanel {...p}/>);
  fireEvent.change(screen.getByLabelText("Decision owner"), { target: { value: "Kept owner" } });
  expect(screen.getByLabelText("Analysis 1 scenario")).toBeInTheDocument();
  view.rerender(<DecisionRecordPanel {...p} active={false}/>);
  expect(screen.queryByLabelText("Analysis 1 scenario")).not.toBeInTheDocument();
  view.rerender(<DecisionRecordPanel {...p}/>);
  expect(screen.getByLabelText("Decision owner")).toHaveValue("Kept owner");
});

it("drops a preview once the decision details change", async () => {
  vi.spyOn(api, "previewDecision").mockResolvedValue(built(record));
  const p = props(); render(<DecisionRecordPanel {...p}/>);
  fill(); await preview();
  expect(screen.getByLabelText("Previewed record")).toBeInTheDocument();
  fireEvent.change(screen.getByLabelText("Rationale"), { target: { value: "A different reason" } });
  expect(screen.queryByLabelText("Previewed record")).not.toBeInTheDocument();
  expect(p.onDirty).toHaveBeenLastCalledWith(false);
});

it("ignores a delayed preview after the project revision changes", async () => {
  let done!: (value: { record: DecisionRecordV2; text: string }) => void;
  vi.spyOn(api, "previewDecision").mockImplementation(() => new Promise(resolve => { done = resolve; }));
  const p = props(); const view = render(<DecisionRecordPanel {...p}/>);
  fill(); await preview();
  view.rerender(<DecisionRecordPanel {...p} fingerprint="changed"/>);
  await act(async () => { done(built(record)); await Promise.resolve(); });
  expect(screen.queryByLabelText("Previewed record")).not.toBeInTheDocument();
});

it("refuses a record built for another project revision", async () => {
  vi.spyOn(api, "previewDecision").mockResolvedValue(built({ ...record, project_fingerprint: "other" }));
  render(<DecisionRecordPanel {...props()}/>);
  fill(); await preview();
  expect(screen.getByRole("alert")).toHaveTextContent("does not match the current project");
  expect(screen.queryByLabelText("Previewed record")).not.toBeInTheDocument();
});

it("pairs bundles with their receipts by exact fingerprint and blocks unrelated files", async () => {
  const spy = vi.spyOn(api, "previewDecision").mockResolvedValue(built(record));
  render(<DecisionRecordPanel {...props()}/>);
  fill();
  const bundle = { compilation_version: 1, compiled_fingerprint: "compiled", digest: "b" };
  const receipt = { receipt_version: 1, original_fingerprint: "compiled", digest: "r" };
  const stray = { receipt_version: 1, original_fingerprint: "elsewhere", digest: "s" };
  await choose("Supporting bundles and copy receipts", file("bundle.json", bundle), file("receipt.json", receipt), file("stray.json", stray));
  expect(screen.getByLabelText("Supporting files")).toHaveTextContent("stray.json: copy receipt matching no selected bundle");
  expect(screen.getByRole("button", { name: "Preview decision record" })).toBeDisabled();
  await choose("Supporting bundles and copy receipts", file("bundle.json", bundle), file("receipt.json", receipt));
  expect(screen.getByLabelText("Supporting files")).toHaveTextContent("bundle.json: bundle with copy receipt");
  await preview();
  expect(spy.mock.calls[0]?.[2]).toEqual([{ artifact: bundle, copy_receipt: receipt }]);
});

it("says when an opened record belongs to another project", async () => {
  const foreign = { ...record, project: { ...record.project, id: "elsewhere", title: "Another study" } };
  vi.spyOn(api, "inspectDecision").mockResolvedValue({ record: foreign, current_project_matches: false, predecessor_verified: null });
  render(<DecisionRecordPanel {...props()}/>);
  await choose("Decision record file", file("record.json", foreign));
  await tick();
  expect(screen.getByLabelText("Opened decision record")).toHaveTextContent("It belongs to another project, Another study (ID elsewhere), and is not a decision about this one.");
  expect(screen.getByLabelText("Opened decision record")).not.toHaveTextContent("shown historically");
});

it("says what was checked in an opened version 1 record", async () => {
  const old = { version: 1, digest: "a".repeat(64), previous_digest: null, project, project_fingerprint: "fp", analyses: [], evidence: null,
    decision: { owner: "Earlier owner", date: "2026-10-31", chosen_alternative_id: "a", rationale: "Earlier", configurations: [], unresolved_assumptions: [], review_triggers: [] } } as unknown as DecisionRecordInspection["record"];
  vi.spyOn(api, "inspectDecision").mockResolvedValue({ record: old, current_project_matches: true, predecessor_verified: null });
  render(<DecisionRecordPanel {...props()}/>);
  await choose("Decision record file", file("old.json", old)); await tick();
  const opened = screen.getByLabelText("Opened decision record");
  expect(opened).toHaveTextContent("Verified in Python: the digest matches and its analyses and any evidence belong to the recorded project. It records exactly the current project.");
  expect(opened).toHaveTextContent("Version 1 record aaaaaaaaaaaa");
});

it("opens a record historically and revises it as a new linked record", async () => {
  const inspection: DecisionRecordInspection = { record, current_project_matches: false, predecessor_verified: null };
  const open = vi.spyOn(api, "inspectDecision").mockResolvedValue(inspection);
  const spy = vi.spyOn(api, "previewDecision").mockResolvedValue(built({ ...record, previous_digest: record.digest }));
  render(<DecisionRecordPanel {...props()}/>);
  await choose("Decision record file", file("record.json", record));
  await tick();
  expect(open).toHaveBeenCalledWith(project, JSON.stringify(record), null, expect.any(AbortSignal));
  expect(screen.getByLabelText("Opened decision record")).toHaveTextContent("shown historically");
  fireEvent.click(screen.getByRole("button", { name: "Revise this record" }));
  expect(screen.getByLabelText("Rationale")).toHaveValue("Because");
  expect(screen.getByText(/Revising record.json/)).toBeInTheDocument();
  fireEvent.change(screen.getByLabelText("Unresolved assumptions (one per line)"), { target: { value: "Changed" } });
  await preview();
  expect(spy.mock.calls[0]?.[3]).toBe(JSON.stringify(record));
  expect(screen.getByLabelText("Previewed record")).toBeInTheDocument();
});

it("sends an opened record file as its own text, so -0.0 reaches Python unchanged", async () => {
  const inspection: DecisionRecordInspection = { record, current_project_matches: true, predecessor_verified: null };
  const open = vi.spyOn(api, "inspectDecision").mockResolvedValue(inspection);
  render(<DecisionRecordPanel {...props()}/>);
  const text = JSON.stringify(record).replace("\"rationale\"", "\"zero\":-0.0,\"rationale\"");
  const f = new File([text], "sealed.json");
  Object.defineProperty(f, "text", { value: () => Promise.resolve(text) });
  await choose("Decision record file", f);
  await tick();
  expect(open.mock.calls[0]?.[1]).toBe(text);
  expect(screen.getByLabelText("Opened decision record")).toHaveTextContent("records exactly the current project");
});

const shippedText = JSON.stringify({ ...record, digest: "s".repeat(64) });
function example() {
  vi.spyOn(api, "examples").mockResolvedValue([{ name: "case", project_id: project.id, title: "Case", description: "", alternatives: 3, criteria: 1, leaves: 1, has_evidence: false, has_decision: true }]);
  vi.spyOn(api, "exampleDecision").mockResolvedValue({ name: "case", project_fingerprint: "fp", record_text: shippedText });
  return vi.spyOn(api, "inspectDecision").mockImplementation((_project, text) => Promise.resolve({ record: JSON.parse(text) as DecisionRecordV2, current_project_matches: true, predecessor_verified: null } as DecisionRecordInspection));
}
const reported = (onRecorded: ReturnType<typeof vi.fn>) => onRecorded.mock.lastCall?.[0] as DecisionState;
const digest = (state: DecisionState) => state.status === "recorded" ? [state.recorded.record.digest.slice(0, 1), Boolean(state.recorded.fromExample)] : state.status;

it("opens on the example's own record, and never checks a chosen predecessor against it", async () => {
  const inspect = example(), onRecorded = vi.fn();
  render(<DecisionRecordPanel {...props()} onRecorded={onRecorded}/>);
  expect(digest(reported(onRecorded))).toBe("loading");
  await tick(); await tick();
  expect(digest(reported(onRecorded))).toEqual(["s", true]);
  expect(screen.getByRole("region", { name: "Opened decision record" })).toHaveTextContent("This record came with the example.");
  await choose("Its predecessor record (optional)", file("before.json", record)); await tick();
  expect(inspect).toHaveBeenCalledOnce(); expect(inspect.mock.calls[0]?.[2]).toBeNull();
  expect(digest(reported(onRecorded))).toEqual(["s", true]);
});

it("keeps the record opened or exported last, whatever is typed afterwards", async () => {
  example(); const onRecorded = vi.fn();
  vi.spyOn(api, "previewDecision").mockResolvedValue(built(record));
  vi.spyOn(downloads, "saveDownload").mockImplementation(() => undefined);
  const p = props(), view = render(<DecisionRecordPanel {...p} onRecorded={onRecorded}/>); await tick(); await tick();
  await choose("Decision record file", file("mine.json", { ...record, digest: "m".repeat(64) })); await tick();
  expect(digest(reported(onRecorded))).toEqual(["m", false]);
  fill(); await preview(); expect(digest(reported(onRecorded))).toEqual(["m", false]); // a preview is not a decision
  fireEvent.click(screen.getByRole("button", { name: "Export decision record" }));
  expect(digest(reported(onRecorded))).toEqual(["d", false]);
  fireEvent.change(screen.getByLabelText("Rationale"), { target: { value: "Something else" } });
  expect(digest(reported(onRecorded))).toEqual(["d", false]);
  view.rerender(<DecisionRecordPanel {...p} fingerprint="changed" onRecorded={onRecorded}/>);
  expect(reported(onRecorded)).toMatchObject({ status: "recorded", recorded: { current_project_matches: false } });
  view.rerender(<DecisionRecordPanel {...p} onRecorded={onRecorded}/>);
  await choose("Decision record file", file("later.json", { ...record, digest: "l".repeat(64) })); await tick();
  expect(digest(reported(onRecorded))).toEqual(["l", false]);
});

it("says that it could not look or check, and tries again", async () => {
  const inspect = example(), onRecorded = vi.fn(); vi.mocked(api.exampleDecision).mockRejectedValueOnce(Error("offline"));
  render(<DecisionRecordPanel {...props()} onRecorded={onRecorded}/>); await tick();
  expect(screen.getByRole("alert")).toHaveTextContent("Could not check whether a decision record came with this project. offline");
  expect(reported(onRecorded).status).toBe("error");
  fireEvent.click(screen.getByRole("button", { name: "Try again" })); await tick(); await tick();
  expect(digest(reported(onRecorded))).toEqual(["s", true]);
  inspect.mockRejectedValueOnce(Error("offline"));
  await choose("Decision record file", file("mine.json", { ...record, digest: "m".repeat(64) })); await tick();
  const state = reported(onRecorded); expect(state.status).toBe("error");
  act(() => { if (state.status === "error") state.retry(); }); await tick();
  expect(digest(reported(onRecorded))).toEqual(["m", false]);
});
