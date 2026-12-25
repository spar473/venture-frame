import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import type { Project } from "../../src/api/types";
import type { DecisionState } from "../../src/components/DecisionRecordPanel";
import { DecisionPage } from "../../src/components/read/DecisionPage";
import type { ReadLinks } from "../../src/components/read/ShortlistPage";
import source from "../../../examples/nz_venture_screening/project.json";

const project = source as unknown as Project, links = { decision: "#there" } as unknown as ReadLinks;
const record = (decision: object, current = true, fromExample = false) => ({ status: "recorded", recorded: { current_project_matches: current, fromExample, record: { project: { id: project.id }, decision: {
  owner: "Partner A", date: "2026-11-04", unresolved_assumptions: [], review_triggers: [], ...decision } } } }) as unknown as DecisionState;

it("says when nothing is recorded, and where to record it", () => {
  render(<DecisionPage project={project} state={{ status: "none" }} links={links}/>);
  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("No decision recorded yet");
  expect(screen.getByRole("link", { name: "Record or open a decision" })).toHaveAttribute("href", "#there");
});
it("says a decision was put off, and what is still open", () => {
  render(<DecisionPage project={project} state={record({ outcome: "deferred", selected_alternative_id: null, unresolved_assumptions: ["x"], review_triggers: ["y", "z"] }, false)} links={links}/>);
  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("The decision was put off");
  expect(screen.getByText(/1 assumption was still open\. 2 events would reopen it\./)).toBeVisible();
  expect(screen.getByText(/rests on an earlier version/)).toBeVisible();
});
it("reads a record in the older format", () => {
  render(<DecisionPage project={project} state={record({ chosen_alternative_id: "captivate" })} links={links}/>);
  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(/^Captivate was chosen for due diligence$/);
  expect(screen.getByText("Decided on 4 November 2026 by Partner A.")).toBeVisible();
  expect(screen.queryByText(/An illustration/)).toBeNull(); // a record of your own is not called one
});
it("does not say that nothing is recorded while it looks, or when it cannot tell", () => {
  const { rerender } = render(<DecisionPage project={project} state={{ status: "loading" }} links={links}/>);
  expect(screen.getByRole("status")).toBeVisible(); expect(screen.queryByText(/No decision recorded/)).toBeNull();
  const retry = vi.fn(); rerender(<DecisionPage project={project} state={{ status: "error", retry }} links={links}/>);
  fireEvent.click(screen.getByRole("button", { name: "Try again" })); expect(retry).toHaveBeenCalledOnce();
  expect(screen.queryByText(/No decision recorded/)).toBeNull();
});
it("says once, right under the heading, that an example's record is an illustration", () => {
  render(<DecisionPage project={project} state={record({ selected_alternative_id: "upstock" }, true, true)} links={links}/>);
  const note = screen.getByText("An illustration, not a real decision or investment advice.");
  expect(note.previousElementSibling).toBe(screen.getByRole("heading", { level: 1, name: "Upstock was chosen for due diligence" }));
});
it("says what for in every bundled venture case, not only the two on the start page", () => {
  const older = { ...project, id: "nz_deeptech_vc_study", alternatives: [{ id: "hyades", name: "Hyades" }] } as unknown as Project;
  render(<DecisionPage project={older} state={record({ selected_alternative_id: "hyades" })} links={links}/>);
  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(/^Hyades was chosen for due diligence$/);
});
it("does not say what for in a project that is not a venture case", () => {
  const suppliers = { ...project, id: "suppliers", alternatives: [{ id: "delta", name: "Delta Parts" }] } as unknown as Project;
  render(<DecisionPage project={suppliers} state={record({ selected_alternative_id: "delta" })} links={links}/>);
  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(/^Delta Parts was chosen$/);
});
