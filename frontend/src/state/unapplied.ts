import { useCallback, useEffect, useState } from "react";
import type { Operation } from "../api/types";

/** Tabs whose edits wait in a draft until they are applied as one change. */
export const DRAFT_TABS = {
  requirements: "Requirements", classes: "Classes", uncertainty: "Uncertainty", outranking: "Outranking", pairwise: "Pairwise",
} as const;
export type DraftTab = keyof typeof DRAFT_TABS;
export const DRAFT_TAB_IDS = Object.keys(DRAFT_TABS) as DraftTab[];

type Apply = (ops: Operation[]) => Promise<boolean>;

/** Tell the editor whether this draft holds work that has not been applied, and hold the draft
 * still while its own Apply runs: the accepted section restarts the draft, so anything typed
 * meanwhile would be dropped. */
export function useDraft(unapplied: boolean, apply: Apply, onUnapplied?: (unapplied: boolean) => void): { applying: boolean; applyDraft: Apply } {
  const [applying, setApplying] = useState(false);
  useEffect(() => { onUnapplied?.(unapplied); }, [unapplied, onUnapplied]);
  const applyDraft = useCallback(async (ops: Operation[]) => {
    setApplying(true);
    try { return await apply(ops); } finally { setApplying(false); }
  }, [apply]);
  return { applying, applyDraft };
}
