import { act, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { hashFor, parseHash, setLeaveGuard, useRoute, type Route } from "../../src/state/navigation";

const at = (place: Extract<Route, { page: "editor" }>["at"]): Route => ({ page: "editor", id: "a b/c", ...(place && { at: place }) });

describe("project addresses", () => {
  it("keeps the plain project address, which names no layer", () => {
    expect(hashFor(at(undefined))).toBe("#/p/a%20b%2Fc");
    expect(parseHash("#/p/a%20b%2Fc")).toEqual(at(undefined));
  });
  it.each<Route>([
    at({ layer: "edit" }),
    at({ layer: "workings" }),
    at({ layer: "workings", page: "sensitivity" }),
    at({ layer: "workings", page: "decision", from: { layer: "edit" } }),
    at({ layer: "read", page: "company", item: "a/b & c", partner: "one two" }),
    at({ layer: "workings", page: "evidence", item: "a", rating: "x&y", partner: "p", from: { layer: "read", page: "company", item: "a" } }),
  ])("reads back what it writes: %j", (route) => expect(parseHash(hashFor(route))).toEqual(route));
  it("opens the project when the rest of the address is unknown, and the start page for no project", () => {
    expect(parseHash("#/p/x/elsewhere")).toEqual({ page: "editor", id: "x" });
    expect(parseHash("#/p/x/workings?from=elsewhere")).toEqual({ page: "editor", id: "x", at: { layer: "workings" } });
    for (const hash of ["", "#/", "#/p/", "#/q/x"]) expect(parseHash(hash)).toEqual({ page: "dashboard" });
    expect(parseHash("#/p/%E0%A4%A")).toEqual({ page: "editor", id: "%E0%A4%A" }); // not valid encoding: no crash
  });
});

describe("moving with unsaved changes", () => {
  const visit = (hash: string) => act(() => { window.history.pushState(null, "", hash); window.dispatchEvent(new HashChangeEvent("hashchange")); });
  beforeEach(() => {
    window.history.replaceState(null, "", "#/p/x");
    setLeaveGuard({ title: "Study", isDirty: () => true, save: vi.fn() });
  });
  afterEach(() => { setLeaveGuard(null); window.history.replaceState(null, "", "#/"); });

  it("never asks while the project stays the same", () => {
    const { result } = renderHook(() => useRoute());
    act(() => result.current.navigate({ page: "editor", id: "x", at: { layer: "workings" } }));
    expect(window.location.hash).toBe("#/p/x/workings");
    visit("#/p/x/edit");
    expect(result.current.route).toEqual({ page: "editor", id: "x", at: { layer: "edit" } });
    expect(result.current.pendingLeave).toBeNull();
  });
  it("still asks before another project or the start page", () => {
    const { result } = renderHook(() => useRoute());
    act(() => result.current.navigate({ page: "editor", id: "x", at: { layer: "workings" } }));
    visit("#/p/y/workings");
    expect(result.current.pendingLeave?.target).toEqual({ page: "editor", id: "y", at: { layer: "workings" } });
    expect(window.location.hash).toBe("#/p/x/workings"); // the address left goes back in place
    act(() => result.current.stay());
    visit("#/");
    expect(result.current.pendingLeave?.target).toEqual({ page: "dashboard" });
  });
});
