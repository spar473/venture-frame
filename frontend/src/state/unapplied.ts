import { useCallback, useEffect, useState } from "react";
import type { Operation } from "../api/types";
import { canonical } from "./analysisContext";

/** Tabs whose edits wait in a draft until they are applied as one change. */
export const DRAFT_TABS = {
  requirements: "Requirements", classes: "Classes", uncertainty: "Uncertainty", outranking: "Outranking", pairwise: "Pairwise",
} as const;
export type DraftTab = keyof typeof DRAFT_TABS;
export const DRAFT_TAB_IDS = Object.keys(DRAFT_TABS) as DraftTab[];

type Apply = (ops: Operation[]) => Promise<boolean>;

/** A draft of one saved section. A changed section (its own Apply, an undo, a reload) restarts it.
 * A change to what it is about (`structure`: criteria, alternatives) carries typed work over to the
 * parts that still exist, because that change was made in another tab. */
export function useDraft<D, B>({ saved, structure, basis, fresh, carry }: {
  saved: unknown; structure: unknown; basis: B; fresh: (basis: B) => D; carry: (draft: D, fresh: D, before: B) => D;
}) {
  const savedKey = canonical(saved), structureKey = canonical(structure);
  const [state, setState] = useState(() => { const initial = fresh(basis); return { savedKey, structureKey, basis, initial, draft: initial }; });
  let current = state;
  if (state.savedKey !== savedKey || state.structureKey !== structureKey) {
    const initial = fresh(basis);
    const keep = state.structureKey !== structureKey && canonical(state.draft) !== canonical(state.initial);
    current = { savedKey, structureKey, basis, initial, draft: keep ? carry(state.draft, initial, state.basis) : initial };
    setState(current);
  }
  const setDraft = (change: (draft: D) => D) => setState((s) => ({ ...s, draft: change(s.draft) }));
  return { draft: current.draft, setDraft, restart: () => setState((s) => ({ ...s, draft: s.initial })),
    edited: canonical(current.draft) !== canonical(current.initial) };
}

/** Tell the editor whether a draft holds work that has not been applied, and hold the draft still
 * while its own Apply runs: the accepted section restarts it, so anything typed meanwhile would be
 * dropped. */
export function useApply(unapplied: boolean, apply: Apply, onUnapplied?: (unapplied: boolean) => void): { applying: boolean; applyDraft: Apply } {
  const [applying, setApplying] = useState(false);
  useEffect(() => { onUnapplied?.(unapplied); }, [unapplied, onUnapplied]);
  const applyDraft = useCallback(async (ops: Operation[]) => {
    setApplying(true);
    try { return await apply(ops); } finally { setApplying(false); }
  }, [apply]);
  return { applying, applyDraft };
}
