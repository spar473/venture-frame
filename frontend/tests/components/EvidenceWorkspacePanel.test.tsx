import { act, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { api, ApiError } from "../../src/api/client";
import type { EvidenceInspection, StarterMaterialization, StarterTemplate } from "../../src/api/types";
import catalogJSON from "../fixtures/starter-catalog.json";
import { EvidenceWorkspacePanel } from "../../src/components/EvidenceWorkspacePanel";
import { project } from "../results/fixture";

beforeEach(() => vi.useFakeTimers());
afterEach(() => { vi.restoreAllMocks(); vi.useRealTimers(); });

const dossier: EvidenceInspection["dossier"] = { schema_version: 1, project_fingerprint: "fp", claims: [{
  id: "quote", alternative_id: "a", criterion_id: "cost", value: 42, unit: "NZD",
  source: { name: "Quotation", reference: "local:quote", location: "p2", date: "2026-10-31", description: "Price per item", classification: "self_reported" },
  origin: { kind: "tool", proposed_by: "Analyst", tool_id: "extractor", tool_version: "1" },
  review: null, uncertainty_lower: null, uncertainty_upper: null, outdated: true,
}] };
const result: EvidenceInspection = { dossier, workspace: { workspace_version: 1, source_project: project, original_dossier: dossier, reviews: [], digest: "workspace" },
  preview: { project_fingerprint: "fp", evidence_digest: "dossier", review_digest: "preview", changes: [], issues: [], missing_measurements: [], unreviewed_claims: ["quote"], outdated_claims: ["quote"], conflicting_cells: [] },
  support_available: true, workspace_exportable: true, support: [{ alternative_id: "a", criterion_id: "cost", measurement: 42, status: "unverified", claim_ids: ["quote"], accepted_claim_ids: [], tag: "unreviewed" }],
  claim_tags: { quote: "unreviewed" } };
const props = () => ({ project, fingerprint: "fp", active: true, onDossier: vi.fn(), onDirty: vi.fn(), onMeasurement: vi.fn() });
async function tick() { await act(async () => { await vi.advanceTimersByTimeAsync(125); }); }
async function choose(text = "{}") {
  const file = new File([text], "dossier.json");
  Object.defineProperty(file, "text", { value: () => Promise.resolve(text) });
  await act(async () => { fireEvent.change(screen.getByLabelText("Evidence dossier or review workspace"), { target: { files: [file] } }); await Promise.resolve(); });
  await tick();
  const claims = screen.queryByLabelText("Evidence claims");
  claims?.querySelectorAll("details").forEach(detail => { detail.open = true; });
}
async function review() {
  fireEvent.click(screen.getByRole("button", { name: "Review Quotation" }));
  fireEvent.change(screen.getByLabelText("Reviewer"), { target: { value: "Reviewer" } });
  await act(async () => { fireEvent.click(screen.getByRole("button", { name: "Preview review" })); await Promise.resolve(); });
}

it("stays read-only until a file is selected and explains provenance, support and affected measurements", async () => {
  const inspect = vi.spyOn(api, "inspectEvidence").mockResolvedValue(result);
  const spy = vi.spyOn(api, "reviewEvidence");
  const p = props();
  render(<EvidenceWorkspacePanel {...p}/>);
  await tick(); expect(inspect).not.toHaveBeenCalled();
  await choose();
  expect(screen.getByLabelText("Evidence claims")).toHaveTextContent("unreviewed · Outdated");
  fireEvent.click(screen.getByRole("button", { name: "Claim details for Quotation" }));
  expect(screen.getByLabelText("Evidence claims")).toHaveTextContent("extractor 1");
  expect(screen.getByText(/Independence does not establish correctness/)).toBeInTheDocument();
  expect(screen.getByLabelText("Measurement support")).toHaveTextContent("unverified");
  fireEvent.click(screen.getByRole("button", { name: "Inspect affected measurement" }));
  expect(p.onMeasurement).toHaveBeenCalledWith("a", "cost");
  expect(spy).not.toHaveBeenCalled();
});

it("previews a backend review and requires explicit confirmation before changing the workspace", async () => {
  vi.spyOn(api, "inspectEvidence").mockResolvedValue(result);
  const candidate = { ...result, workspace: { ...result.workspace, digest: "candidate" } };
  const spy = vi.spyOn(api, "reviewEvidence").mockResolvedValue(candidate);
  const p = props(); render(<EvidenceWorkspacePanel {...p}/>);
  await choose(); await review();
  expect(spy.mock.calls[0]?.slice(0, 2)).toEqual([project, result.workspace]);
  expect(spy.mock.calls[0]?.[2].claim_id).toBe("quote");
  expect(spy.mock.calls[0]?.[2].review).toMatchObject({ reviewer: "Reviewer", status: "accepted" });
  expect(spy.mock.calls[0]?.[3]).toBe("preview");
  expect(p.onDirty).not.toHaveBeenCalledWith(true);
  expect(screen.getByRole("button", { name: "Confirm review in workspace" })).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Confirm review in workspace" }));
  await tick();
  expect(p.onDirty).toHaveBeenLastCalledWith(true);
  expect(screen.getByLabelText("Evidence dossier or review workspace")).toBeDisabled();
  expect(api.inspectEvidence).toHaveBeenLastCalledWith(project, candidate.workspace, expect.any(AbortSignal));
});

it("invalidates a preview when the review intent changes", async () => {
  vi.spyOn(api, "inspectEvidence").mockResolvedValue(result);
  vi.spyOn(api, "reviewEvidence").mockResolvedValue(result);
  render(<EvidenceWorkspacePanel {...props()}/>);
  await choose(); await review();
  fireEvent.change(screen.getByLabelText("Review note"), { target: { value: "Changed rationale" } });
  expect(screen.queryByRole("button", { name: "Confirm review in workspace" })).not.toBeInTheDocument();
});

it("explains backend acceptance refusals and leaves the current dossier intact", async () => {
  vi.spyOn(api, "inspectEvidence").mockResolvedValue(result);
  vi.spyOn(api, "reviewEvidence").mockRejectedValue(new ApiError(422, "VALIDATION_FAILED", "Project has one validation error", [
    { code: "EVIDENCE_MULTIPLE_ACCEPTED", path: "performances[a,cost]", message: "only one claim may be accepted for a cell" },
  ]));
  const p = props(); render(<EvidenceWorkspacePanel {...p}/>);
  await choose(); await review();
  expect(screen.getByRole("alert")).toHaveTextContent("only one claim may be accepted for a cell");
  expect(screen.queryByRole("button", { name: "Confirm review in workspace" })).not.toBeInTheDocument();
  expect(p.onDirty).not.toHaveBeenCalledWith(true);
});

it("ignores a review response arriving after a project revision changes", async () => {
  vi.spyOn(api, "inspectEvidence").mockResolvedValue(result);
  let resolve!: (value: EvidenceInspection) => void;
  vi.spyOn(api, "reviewEvidence").mockImplementation(() => new Promise(done => { resolve = done; }));
  const p = props(); const view = render(<EvidenceWorkspacePanel {...p}/>);
  await choose(); await review();
  view.rerender(<EvidenceWorkspacePanel {...p} fingerprint="changed"/>);
  await act(async () => { resolve(result); await Promise.resolve(); });
  expect(screen.queryByRole("button", { name: "Confirm review in workspace" })).not.toBeInTheDocument();
  expect(p.onDirty).not.toHaveBeenCalledWith(true);
});

it("shows stale dossier errors and blocks review while preserving workspace export", async () => {
  vi.spyOn(api, "inspectEvidence").mockResolvedValue({ ...result, support_available: false, support: [], preview: { ...result.preview, issues: [{ severity: "error", code: "EVIDENCE_STALE_PROJECT", message: "Dossier changed", path: "" }] } });
  render(<EvidenceWorkspacePanel {...props()}/>);
  await choose();
  fireEvent.click(within(screen.getByRole("alert")).getByRole("button", { name: "Details for this message" }));
  expect(screen.getByRole("alert")).toHaveTextContent("EVIDENCE_STALE_PROJECT");
  expect(screen.getByRole("button", { name: "Review Quotation" })).toBeDisabled();
  expect(screen.getByRole("button", { name: "Export review workspace" })).toBeEnabled();
  expect(screen.queryByLabelText("Measurement support")).not.toBeInTheDocument();
});

it("rejects mismatched inspections and malformed local JSON", async () => {
  vi.spyOn(api, "inspectEvidence").mockResolvedValue({ ...result, preview: { ...result.preview, project_fingerprint: "wrong" } });
  render(<EvidenceWorkspacePanel {...props()}/>);
  await choose();
  expect(screen.getByRole("alert")).toHaveTextContent("does not match");
  await choose("not json");
  expect(screen.getByRole("alert")).toHaveTextContent("Could not read evidence JSON");
});

function bundledStarter(fingerprint: string) {
  vi.spyOn(api, "starterTemplates").mockResolvedValue(catalogJSON as StarterTemplate[]);
  return vi.spyOn(api, "instantiateStarter").mockResolvedValue({ receipt: { project_fingerprint: fingerprint },
    artifacts: { evidence: { kind: "evidence_dossier", label: "Study evidence", schema_version: 1, value: dossier } } } as unknown as StarterMaterialization);
}

it("offers the study's own evidence in one action when the project is exactly its worked example", async () => {
  const instantiate = bundledStarter("fp");
  const inspect = vi.spyOn(api, "inspectEvidence").mockResolvedValue(result);
  render(<EvidenceWorkspacePanel {...props()}/>);
  await act(async () => { await vi.advanceTimersByTimeAsync(1); });
  expect(instantiate).toHaveBeenCalledWith(expect.objectContaining({ template_id: "venture_screening_study", mode: "worked_example" }));
  fireEvent.click(screen.getByRole("button", { name: "Open the study's evidence" }));
  await tick();
  expect(inspect).toHaveBeenCalledWith(project, dossier, expect.any(AbortSignal));
  expect(screen.queryByRole("button", { name: "Open the study's evidence" })).not.toBeInTheDocument();
});

it("explains what to load when the project is not a starter's worked example", async () => {
  bundledStarter("another revision");
  render(<EvidenceWorkspacePanel {...props()}/>);
  await act(async () => { await vi.advanceTimersByTimeAsync(1); });
  expect(screen.queryByRole("button", { name: "Open the study's evidence" })).not.toBeInTheDocument();
  expect(screen.getByText(/Load an evidence dossier: a JSON file of sourced claims/)).toBeInTheDocument();
});

function bundledExample(fingerprint: string, projectId = project.id) {
  vi.spyOn(api, "starterTemplates").mockResolvedValue([]);
  vi.spyOn(api, "examples").mockResolvedValue([{ name: "velocity_example", project_id: projectId, title: "Velocity", description: "", alternatives: 6, criteria: 13, leaves: 1, has_evidence: true, has_decision: false }]);
  return vi.spyOn(api, "exampleEvidence").mockResolvedValue({ name: "velocity_example", title: "Velocity analyst assessment", project_fingerprint: fingerprint, dossier });
}

it("offers a bundled example's shipped evidence for an unchanged copy of that example", async () => {
  const fetched = bundledExample("fp");
  const inspect = vi.spyOn(api, "inspectEvidence").mockResolvedValue(result);
  render(<EvidenceWorkspacePanel {...props()}/>);
  await act(async () => { await vi.advanceTimersByTimeAsync(1); });
  expect(fetched).toHaveBeenCalledWith("velocity_example");
  expect(screen.getByText(/The sourced claims shipped with Velocity analyst assessment/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Open the study's evidence" }));
  await tick();
  expect(inspect).toHaveBeenCalledWith(project, dossier, expect.any(AbortSignal));
});

it("does not offer an example's evidence for an edited copy or another project", async () => {
  bundledExample("an earlier revision");
  const view = render(<EvidenceWorkspacePanel {...props()}/>);
  await act(async () => { await vi.advanceTimersByTimeAsync(1); });
  expect(screen.queryByRole("button", { name: "Open the study's evidence" })).not.toBeInTheDocument();
  view.unmount(); vi.restoreAllMocks();
  const fetched = bundledExample("fp", "another-project");
  render(<EvidenceWorkspacePanel {...props()}/>);
  await act(async () => { await vi.advanceTimersByTimeAsync(1); });
  expect(fetched).not.toHaveBeenCalled();
  expect(screen.queryByRole("button", { name: "Open the study's evidence" })).not.toBeInTheDocument();
});

it("keeps an unconfirmed review and loaded workspace when its screen is temporarily replaced", async () => {
  vi.spyOn(api, "inspectEvidence").mockResolvedValue(result);
  const candidate = { ...result, workspace: { ...result.workspace, digest: "candidate" } };
  const reviewed = vi.spyOn(api, "reviewEvidence").mockResolvedValue(candidate);
  const p = props();
  const view = render(<EvidenceWorkspacePanel {...p} renderWorkspace={workspace => workspace}/>);
  await choose(); await review();
  expect(screen.getByRole("button", { name: "Confirm review in workspace" })).toBeVisible();
  view.rerender(<EvidenceWorkspacePanel {...p} renderWorkspace={() => <p>Presentation screen</p>}/>);
  expect(screen.getByText("Presentation screen")).toBeVisible(); expect(screen.queryByRole("button", { name: "Confirm review in workspace" })).toBeNull();
  view.rerender(<EvidenceWorkspacePanel {...p} renderWorkspace={workspace => workspace}/>);
  expect(screen.getByRole("button", { name: "Confirm review in workspace" })).toBeVisible();
  expect(screen.getByLabelText("Reviewer")).toHaveValue("Reviewer"); expect(reviewed).toHaveBeenCalledOnce();
  expect(p.onDirty).not.toHaveBeenCalledWith(true);
});

it("shares the same one-action evidence loader while hidden without changing claims or recording reviews", async () => {
  bundledStarter("fp");
  const inspect = vi.spyOn(api, "inspectEvidence").mockResolvedValue(result), review = vi.spyOn(api, "reviewEvidence"), edit = vi.spyOn(api, "edit");
  const before = structuredClone(dossier), source = structuredClone(project);
  const offer = vi.fn<(value: { title: string; load: () => void } | null) => void>();
  render(<EvidenceWorkspacePanel {...props()} active={false} onStudyEvidence={offer}/>);
  await act(async () => { await vi.advanceTimersByTimeAsync(1); });
  const shared = offer.mock.calls.map(([value]) => value).find(value => value !== null);
  if (!shared) throw Error("no shared evidence offer");
  act(() => shared.load()); await tick();
  expect(inspect).toHaveBeenCalledWith(project, dossier, expect.any(AbortSignal));
  expect(review).not.toHaveBeenCalled(); expect(edit).not.toHaveBeenCalled(); expect(dossier).toEqual(before); expect(project).toEqual(source);
});
