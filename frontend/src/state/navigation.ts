import { useCallback, useEffect, useRef, useState } from "react";

/** The layers of one project, as they are spelled in an address. */
export type Layer = "read" | "workings" | "edit";
const LAYERS: readonly Layer[] = ["read", "workings", "edit"];

/** Where in a project: a layer, one of its pages, and the place a link came from. */
export interface Place {
  layer: Layer;
  page?: string;
  /** What the page is about, such as a company. */
  item?: string;
  /** The rating a page about a company points at. */
  rating?: string;
  /** The weight profile to look through. A place with one opens under it. */
  partner?: string;
  /** The place a Workings page leads back to. It is part of the address, so a reload keeps it. */
  from?: Place;
}

/** `at` is absent for the plain project address, which opens the layer last used. */
export type Route = { page: "dashboard" } | { page: "editor"; id: string; at?: Place };

const decode = (text: string): string => {
  try { return decodeURIComponent(text); } catch { return text; }
};

function parsePlace(path: string, query = ""): Place | undefined {
  const [layer, page, item] = path.split("/").map(decode);
  const known = LAYERS.find((name) => name === layer);
  if (!known) return undefined;
  const search = new URLSearchParams(query), back = search.get("from"), partner = search.get("partner"), rating = search.get("rating");
  const from = back ? parsePlace(back) : undefined;
  return { layer: known, ...(page && { page }), ...(page && item && { item }), ...(page && item && rating && { rating }), ...(partner && { partner }), ...(from && { from }) };
}

function placePath(place: Place): string {
  return [place.layer, place.page, place.item].filter((part) => part !== undefined).map(encodeURIComponent).join("/");
}

function placeText(place: Place): string {
  const query = new URLSearchParams();
  if (place.rating) query.set("rating", place.rating);
  if (place.partner) query.set("partner", place.partner);
  if (place.from) query.set("from", placePath(place.from));
  const text = query.toString();
  return placePath(place) + (text && `?${text}`);
}

/** The Workings pages that explain a number on a Read page. The rest are the analysis screens. */
export type WorkingName = "points" | "reruns";
export const workingName = (place: Place | undefined): WorkingName | null =>
  place?.layer === "workings" && (place.page === "points" || place.page === "reruns") ? place.page : null;

export function parseHash(hash: string): Route {
  const m = /^#\/p\/([^/?]+)(?:\/([^?]*))?(?:\?(.*))?$/.exec(hash);
  if (!m?.[1]) return { page: "dashboard" };
  const at = m[2] ? parsePlace(m[2], m[3]) : undefined;
  return { page: "editor", id: decode(m[1]), ...(at && { at }) };
}

export function hashFor(route: Route): string {
  if (route.page !== "editor") return "#/";
  return `#/p/${encodeURIComponent(route.id)}${route.at ? `/${placeText(route.at)}` : ""}`;
}

/** Moving inside one project keeps its working copy, so it is never a reason to ask about it. */
const sameProject = (a: Route, b: Route): boolean => a.page === "editor" && b.page === "editor" && a.id === b.id;

/** Registered by the editor while a project is open, so leaving can be confirmed. */
export interface LeaveGuard {
  title: string;
  isDirty: () => boolean;
  /** Resolves true if the working copy is now safely stored. */
  save: () => Promise<boolean>;
}

let guard: LeaveGuard | null = null;
export function setLeaveGuard(next: LeaveGuard | null): void {
  guard = next;
}

export interface RouterState {
  route: Route;
  /** `replace` moves without a history entry, so Back skips the address being left. */
  navigate: (to: Route, options?: { replace?: boolean }) => void;
  /** Set while the user is being asked what to do with unsaved changes. */
  pendingLeave: { target: Route; title: string } | null;
  saveAndLeave: () => Promise<void>;
  discardAndLeave: () => void;
  stay: () => void;
}

export function useRoute(): RouterState {
  const [route, setRoute] = useState<Route>(() => parseHash(window.location.hash));
  const routeRef = useRef(route);
  const asking = useRef(false); // one question allows one leave: a double click must not go back twice
  const [pendingLeave, setPendingLeave] = useState<RouterState["pendingLeave"]>(null);

  const go = useCallback((next: Route) => {
    routeRef.current = next;
    setRoute(next);
  }, []);

  useEffect(() => {
    const onHash = () => {
      const next = parseHash(window.location.hash);
      const current = routeRef.current;
      if (hashFor(next) === hashFor(current)) return;
      if (!sameProject(next, current) && guard?.isDirty()) {
        // Put the project's address back as a new entry: replacing this one would remove the page
        // the user was going to, and a later Back would then leave the app.
        window.history.pushState(null, "", hashFor(current));
        asking.current = true;
        setPendingLeave({ target: next, title: guard.title });
        return;
      }
      go(next);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, [go]);

  const navigate = useCallback((to: Route, options: { replace?: boolean } = {}) => {
    if (!sameProject(to, routeRef.current)) { window.location.hash = hashFor(to); return; }
    if (hashFor(to) === hashFor(routeRef.current)) return;
    if (options.replace) window.history.replaceState(null, "", hashFor(to));
    else window.history.pushState(null, "", hashFor(to));
    go(to);
  }, [go]);

  const leave = useCallback(
    (target: Route) => {
      if (!asking.current) return;
      asking.current = false;
      setPendingLeave(null);
      setLeaveGuard(null);
      go(target);
      window.history.back(); // the entry behind the one onHash put back is always the target
    },
    [go],
  );

  return {
    route,
    navigate,
    pendingLeave,
    saveAndLeave: async () => {
      if (!pendingLeave) return;
      if (await guard?.save()) leave(pendingLeave.target);
      else setPendingLeave(null); // save failed or conflicted: stay; the editor shows why
    },
    discardAndLeave: () => {
      if (pendingLeave) leave(pendingLeave.target);
    },
    stay: () => {
      asking.current = false;
      setPendingLeave(null);
    },
  };
}
