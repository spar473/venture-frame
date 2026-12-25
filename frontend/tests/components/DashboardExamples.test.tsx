import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { ApiError, api } from "../../src/api/client";
import type { ExampleInfo, ProjectDocument, StarterTemplate } from "../../src/api/types";
import { Dashboard } from "../../src/components/Dashboard";
import { viewIntent } from "../../src/state/viewMode";

const velocity: ExampleInfo = {
  name: "velocity_100k_winners_analyst_2026", project_id: "velocity", title: "Venture screening: Velocity winners (analyst assessment)",
  description: "", alternatives: 6, criteria: 13, leaves: 9, has_evidence: true, has_decision: false,
};
const other: ExampleInfo = { ...velocity, name: "supplier_selection", project_id: "supplier", title: "Supplier selection" };

beforeEach(() => {
  sessionStorage.clear();
  vi.spyOn(api, "listProjects").mockResolvedValue({ projects: [], unreadable: [] });
  vi.spyOn(api, "listTrash").mockResolvedValue([]);
  vi.spyOn(api, "starterTemplates").mockResolvedValue([]);
  vi.spyOn(api, "examples").mockResolvedValue([velocity, other]);
});
afterEach(() => { vi.restoreAllMocks(); });

it("offers the configured example as a start card that opens in Read", async () => {
  vi.spyOn(api, "importExample").mockResolvedValue({ project: { id: "velocity-copy" } } as unknown as ProjectDocument);
  const open = vi.fn();
  render(<Dashboard onOpen={open} />);
  fireEvent.click(await screen.findByRole("button", { name: /^Pre-seed screening: Velocity winners/ }));
  await waitFor(() => expect(open).toHaveBeenCalledWith("velocity-copy"));
  expect(api.importExample).toHaveBeenCalledWith("velocity_100k_winners_analyst_2026", "error");
  expect(viewIntent("velocity-copy").view).toBe("read");
  expect(screen.queryByRole("button", { name: /^Supplier selection/ })).toBeNull(); // only configured examples become cards
});

it("leaves other examples in Builder view", async () => {
  vi.spyOn(api, "importExample").mockResolvedValue({ project: { id: "supplier-copy" } } as unknown as ProjectDocument);
  const open = vi.fn();
  render(<Dashboard onOpen={open} />);
  fireEvent.click(await screen.findByRole("button", { name: "Examples…" }));
  fireEvent.click(await screen.findByRole("button", { name: /^Add to my projects: Supplier selection/ }));
  await waitFor(() => expect(open).toHaveBeenCalledWith("supplier-copy"));
  expect(viewIntent("supplier-copy").view).toBe("builder");
});

it("folds historical snapshots in Examples… and keeps them addable", async () => {
  const historical: ExampleInfo = { ...velocity, name: "velocity_100k_winners", project_id: "award-day", title: "Velocity winners: early venture diligence" };
  vi.mocked(api.examples).mockResolvedValue([velocity, historical]);
  vi.spyOn(api, "importExample").mockResolvedValue({ project: { id: "award-day-copy" } } as unknown as ProjectDocument);
  const open = vi.fn();
  render(<Dashboard onOpen={open} />);
  fireEvent.click(await screen.findByRole("button", { name: "Examples…" }));
  const history = (await screen.findByText("Historical snapshots (1)")).closest("details");
  expect(history).not.toBeNull(); expect(history).not.toHaveAttribute("open");
  expect(screen.getByRole("button", { name: `Add to my projects: ${velocity.title}` }).closest("details")).toBeNull();
  expect(screen.getByRole("button", { name: `Add to my projects: ${historical.title}`, hidden: true }).closest("details")).toBe(history);
  fireEvent.click(screen.getByText("Historical snapshots (1)"));
  fireEvent.click(screen.getByRole("button", { name: `Add to my projects: ${historical.title}` }));
  await waitFor(() => expect(open).toHaveBeenCalledWith("award-day-copy"));
  expect(viewIntent("award-day-copy").view).toBe("builder");
});

it("folds the other readings of a case away, so they do not look like separate cases", async () => {
  const study: ExampleInfo = { ...velocity, name: "nz_venture_screening", project_id: "nz_venture_screening_study", title: "Venture screening: NZ startups" };
  const reading = (name: string): ExampleInfo => ({ ...study, name: `nz_venture_screening_${name}`, project_id: name, title: `NZ startups, ${name}` });
  vi.mocked(api.examples).mockResolvedValue([study, reading("claims_haircut"), reading("claims_shaken")]);
  render(<Dashboard onOpen={vi.fn()} />);
  fireEvent.click(await screen.findByRole("button", { name: "Examples…" }));
  const fold = (await screen.findByText("Other readings of a case (2)")).closest("details");
  expect(fold).not.toBeNull(); expect(fold).not.toHaveAttribute("open");
  expect(screen.getByRole("button", { name: `Add to my projects: ${study.title}` }).closest("details")).toBeNull();
  for (const name of ["claims_haircut", "claims_shaken"])
    expect(screen.getByRole("button", { name: `Add to my projects: NZ startups, ${name}`, hidden: true }).closest("details")).toBe(fold);
});

it("opens an already-stored start-card example directly in Read without re-importing", async () => {
  const study: ExampleInfo = { ...velocity, name: "nz_venture_screening", project_id: "nz_venture_screening_study", title: "Venture screening: NZ startups" };
  vi.mocked(api.examples).mockResolvedValue([study, velocity]);
  vi.mocked(api.listProjects).mockResolvedValue({
    projects: [{
      id: study.project_id, title: study.title, description: "", decision_maker: "", alternatives: 8, criteria: 20, leaves: 16, updated_at: null, fingerprint: "fp",
      validation: { ok: true, errors: 0, warnings: 0, unknown: 0 },
    }],
    unreadable: [],
  } as unknown as Awaited<ReturnType<typeof api.listProjects>>);
  const imported = vi.spyOn(api, "importExample");
  const open = vi.fn();
  render(<Dashboard onOpen={open} />);
  fireEvent.click(await screen.findByRole("button", { name: /^Venture screening/ }));
  await waitFor(() => expect(open).toHaveBeenCalledWith(study.project_id));
  expect(imported).not.toHaveBeenCalled();
  expect(viewIntent(study.project_id).view).toBe("read");
});

it("opens an already-stored start-card example directly in Read on 409 PROJECT_EXISTS", async () => {
  const study: ExampleInfo = { ...velocity, name: "nz_venture_screening", project_id: "nz_venture_screening_study", title: "Venture screening: NZ startups" };
  vi.mocked(api.examples).mockResolvedValue([study, velocity]);
  vi.spyOn(api, "importExample").mockRejectedValue(new ApiError(409, "PROJECT_EXISTS", "Already exists"));
  const open = vi.fn();
  render(<Dashboard onOpen={open} />);
  fireEvent.click(await screen.findByRole("button", { name: /^Venture screening/ }));
  await waitFor(() => expect(open).toHaveBeenCalledWith(study.project_id));
  expect(screen.queryByText("Example already added")).toBeNull();
  expect(viewIntent(study.project_id).view).toBe("read");
});

it("shows unknown ratings as an open count, not as errors to fix", async () => {
  const summary = (id: string, errors: number, unknown: number) => ({
    id, title: id, description: "", decision_maker: "", alternatives: 6, criteria: 13, leaves: 9, updated_at: null, fingerprint: id,
    validation: { ok: false, errors, warnings: 0, unknown },
  });
  vi.mocked(api.listProjects).mockResolvedValue({ projects: [summary("only-unknown", 12, 12), summary("mixed", 3, 1)], unreadable: [] } as unknown as Awaited<ReturnType<typeof api.listProjects>>);
  render(<Dashboard onOpen={vi.fn()} />);
  expect(await screen.findByText("12 unknown")).toHaveClass("pill", "unknown");
  expect(screen.queryByText("12 to fix")).toBeNull();
  expect(screen.getByText("2 to fix")).toHaveClass("pill", "bad");
  expect(screen.getByText("1 unknown")).toBeInTheDocument();
});

const starter = (id: string, title: string) => ({ id, title, description: "", tasks: [], artifacts: [], version: "1", digest: "d" }) as unknown as StarterTemplate;
const invented = starter("venture_screening", "Evidence and model workflows (invented data)");

it("puts the two real cases first, then Blank, and lists the invented data in Examples… instead", async () => {
  const study: ExampleInfo = { ...velocity, name: "nz_venture_screening", project_id: "nz_venture_screening_study", title: "Venture screening: NZ startups" };
  vi.mocked(api.examples).mockResolvedValue([velocity, other, study]);
  vi.mocked(api.starterTemplates).mockResolvedValue([starter("blank", "Blank"), invented]);
  vi.spyOn(api, "templates").mockResolvedValue([{ name: "blank" }]);
  Element.prototype.scrollIntoView = vi.fn(); // jsdom has no layout
  const { container } = render(<Dashboard onOpen={vi.fn()} />);
  await screen.findByRole("button", { name: /^Blank/ }); await screen.findByRole("button", { name: /^Venture screening/ });
  expect([...container.querySelectorAll(".starter-title")].map(e => e.textContent)).toEqual(["Venture screening", "Pre-seed screening: Velocity winners", "Blank"]);
  // It still opens the way its card did: New project…, at that starter.
  fireEvent.click(screen.getByRole("button", { name: "Examples…" }));
  // It waits for the list above it, so the window does not open with the keyboard on its last entry.
  expect(screen.getByRole("button", { name: "Close" })).toHaveFocus();
  expect(screen.queryByRole("button", { name: `Open ${invented.title}` })).toBeNull();
  fireEvent.click(await screen.findByRole("button", { name: `Open ${invented.title}` }));
  expect(await screen.findByRole("dialog", { name: "New project" })).toBeVisible();
  expect(await screen.findByRole("article", { name: `${invented.title} starter` })).toHaveClass("focused");
});

it("counts companies in a venture case, alternatives elsewhere, and criteria without the tree's groups", async () => {
  const summary = (id: string, alternatives: number, leaves: number) => ({
    id, title: id, description: "", decision_maker: "", alternatives, criteria: 24, leaves, updated_at: null, fingerprint: id,
    validation: { ok: true, errors: 0, warnings: 0, unknown: 0 },
  });
  vi.mocked(api.listProjects).mockResolvedValue({ projects: [summary("nz_venture_screening_study", 8, 19), summary("mine", 5, 8), summary("small", 1, 1)], unreadable: [] } as unknown as Awaited<ReturnType<typeof api.listProjects>>);
  vi.mocked(api.examples).mockResolvedValue([{ ...velocity, project_id: "velocity_100k_winners_analyst_2026" }, other]);
  render(<Dashboard onOpen={vi.fn()} />);
  const cells = async (title: string) => within((await screen.findByRole("link", { name: title })).closest("tr") as HTMLElement).getAllByRole("cell").slice(1, 3).map(c => c.textContent);
  expect(await cells("nz_venture_screening_study")).toEqual(["8 companies", "19 criteria"]);
  expect(await cells("mine")).toEqual(["5 alternatives", "8 criteria"]);
  expect(await cells("small")).toEqual(["1 alternative", "1 criterion"]);
  fireEvent.click(screen.getByRole("button", { name: "Examples…" }));
  expect(await screen.findByText("6 companies · 9 criteria")).toBeVisible();
  expect(screen.getByText("6 alternatives · 9 criteria")).toBeVisible();
});
