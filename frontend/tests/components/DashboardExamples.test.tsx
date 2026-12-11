import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { api } from "../../src/api/client";
import type { ExampleInfo, ProjectDocument } from "../../src/api/types";
import { Dashboard } from "../../src/components/Dashboard";
import { viewIntent } from "../../src/state/viewMode";

const velocity: ExampleInfo = {
  name: "velocity_100k_winners_analyst_2026", project_id: "velocity", title: "Venture screening: Velocity winners (analyst assessment)",
  description: "", alternatives: 6, criteria: 13,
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

it("offers the configured example as a start card that opens in Analyst view on Results", async () => {
  vi.spyOn(api, "importExample").mockResolvedValue({ project: { id: "velocity-copy" } } as unknown as ProjectDocument);
  const open = vi.fn();
  render(<Dashboard onOpen={open} />);
  fireEvent.click(await screen.findByRole("button", { name: /^Pre-seed screening: Velocity winners/ }));
  await waitFor(() => expect(open).toHaveBeenCalledWith("velocity-copy"));
  expect(api.importExample).toHaveBeenCalledWith("velocity_100k_winners_analyst_2026", "error");
  expect(viewIntent("velocity-copy").view).toBe("analyst");
  expect(screen.queryByRole("button", { name: /^Supplier selection/ })).toBeNull(); // only configured examples become cards
});

it("leaves other examples in Builder view", async () => {
  vi.spyOn(api, "importExample").mockResolvedValue({ project: { id: "supplier-copy" } } as unknown as ProjectDocument);
  const open = vi.fn();
  render(<Dashboard onOpen={open} />);
  fireEvent.click(await screen.findByRole("button", { name: "Examples…" }));
  fireEvent.click(await screen.findByRole("button", { name: /^Add Supplier selection/ }));
  await waitFor(() => expect(open).toHaveBeenCalledWith("supplier-copy"));
  expect(viewIntent("supplier-copy").view).toBe("builder");
});
