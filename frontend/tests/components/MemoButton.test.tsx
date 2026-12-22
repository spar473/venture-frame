import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { api } from "../../src/api/client";
import * as downloads from "../../src/components/results/downloads";
import { MemoButton } from "../../src/components/results/MemoButton";
import { MEMO_WORDING } from "../../src/product";
import type { AnalysisContext } from "../../src/state/analysisContext";
import { projectWith, node } from "../fixtures";

afterEach(() => { vi.restoreAllMocks(); });

const project = { ...projectWith([node("c")]), alternatives: [{ id: "a", name: "A", metadata: {} }, { id: "b", name: "B", metadata: {} }] };
const context = {
  fingerprint: "fp", configuration: { method: "mavt", weight_profile_id: null, scenario_id: null, parameters: {} },
  resolvedProfileId: null, scenarioId: null, profileId: null, criterionId: null, method: null, parameters: null,
} as unknown as AnalysisContext;
const file = () => Promise.resolve({ blob: new Blob(["<html></html>"]), filename: "brief-b.html" });

it("the product wording equals the file that builds the committed showcase memos", () => {
  const committed = JSON.parse(readFileSync(resolve(__dirname, "../../../cases/memos/wording.json"), "utf8")) as unknown;
  expect(MEMO_WORDING).toEqual(committed);
});

it("downloads the chosen company's memo with the product wording, the dossier and no decision by default", async () => {
  const request = vi.spyOn(api, "exportAlternativeBrief").mockImplementation(file);
  const save = vi.spyOn(downloads, "saveDownload").mockImplementation(() => undefined);
  const dossier = { schema_version: 1, project_fingerprint: "x", claims: [] };
  render(<MemoButton project={project} context={context} dossier={dossier as never} trial={{ active: false, generation: 0 }}/>);
  fireEvent.change(screen.getByLabelText("Memo for"), { target: { value: "b" } });
  fireEvent.click(screen.getByRole("button", { name: "Download screening memo" }));
  await waitFor(() => expect(save).toHaveBeenCalledOnce());
  const [body, fingerprint] = request.mock.calls[0] ?? [];
  expect(fingerprint).toBe("fp");
  expect(body?.alternative_id).toBe("b"); expect(body?.dossier).toEqual(dossier); expect(body?.wording).toEqual(MEMO_WORDING);
  expect(body && ("decision" in body || "decision_text" in body)).toBe(false);
  expect(save.mock.calls[0]?.[1]).toBe("brief-b.html");
});

it("sends a memo date only when the user chose one", async () => {
  const request = vi.spyOn(api, "exportAlternativeBrief").mockImplementation(file);
  vi.spyOn(downloads, "saveDownload").mockImplementation(() => undefined);
  render(<MemoButton project={project} context={context} trial={{ active: false, generation: 0 }}/>);
  const button = screen.getByRole("button", { name: "Download screening memo" });
  fireEvent.click(button);
  await waitFor(() => expect(request).toHaveBeenCalledTimes(1)); await waitFor(() => expect(button).toBeEnabled());
  expect("generated_on" in (request.mock.calls[0]?.[0] ?? {})).toBe(false);
  fireEvent.change(screen.getByLabelText("Memo date (optional)"), { target: { value: "2026-12-23" } });
  fireEvent.click(button);
  await waitFor(() => expect(request).toHaveBeenCalledTimes(2));
  expect(request.mock.calls[1]?.[0].generated_on).toBe("2026-12-23");
});

it("sends a chosen decision record file as its own text, for Python to verify", async () => {
  const request = vi.spyOn(api, "exportAlternativeBrief").mockImplementation(file);
  vi.spyOn(downloads, "saveDownload").mockImplementation(() => undefined);
  render(<MemoButton project={project} context={context} trial={{ active: false, generation: 0 }}/>);
  const text = '{"version": 2, "digest": "d", "x": -0.0}';
  const record = new File([text], "decision.json", { type: "application/json" });
  fireEvent.change(screen.getByLabelText(/Decision record/), { target: { files: [record] } });
  expect(await screen.findByText("Uses decision.json; it is verified before it is shown.")).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: "Download screening memo" }));
  await waitFor(() => expect(request).toHaveBeenCalledOnce());
  expect(request.mock.calls[0]?.[0].decision_text).toBe(text);  // unparsed: -0.0 survives
  expect(request.mock.calls[0]?.[0].alternative_id).toBe("a");
});

it("refuses a file that is not JSON and is disabled during a what-if trial", async () => {
  const request = vi.spyOn(api, "exportAlternativeBrief").mockImplementation(file);
  const { rerender } = render(<MemoButton project={project} context={context} trial={{ active: false, generation: 0 }}/>);
  fireEvent.change(screen.getByLabelText(/Decision record/), { target: { files: [new File(["not json"], "x.json")] } });
  expect(await screen.findByRole("alert")).toHaveTextContent("x.json is not a JSON decision record.");
  rerender(<MemoButton project={project} context={context} trial={{ active: true, generation: 1 }}/>);
  const button = screen.getByRole("button", { name: "Download screening memo" });
  expect(button).toBeDisabled(); fireEvent.click(button); expect(request).not.toHaveBeenCalled();
});

it("asks for a half-typed date to be finished instead of leaving it out", () => {
  const request = vi.spyOn(api, "exportAlternativeBrief").mockImplementation(file);
  render(<MemoButton project={project} context={context} trial={{ active: false, generation: 0 }}/>);
  const field = screen.getByLabelText("Memo date (optional)");
  // jsdom has no half-typed state; a browser reports it as an empty value with badInput set.
  Object.defineProperty(field, "validity", { value: { badInput: true } });
  fireEvent.click(screen.getByRole("button", { name: "Download screening memo" }));
  expect(screen.getByRole("alert")).toHaveTextContent("Finish or clear the date first.");
  expect(request).not.toHaveBeenCalled();
});
