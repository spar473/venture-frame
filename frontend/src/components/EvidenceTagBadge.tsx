import type { EvidenceTag } from "../api/types";
import { EVIDENCE_TAG_TEXT } from "../product";

/** Displays a tag the engine derived; never derives one. */
export function EvidenceTagBadge({ tag }: { tag: EvidenceTag | null | undefined }) {
  if (!tag) return null;
  const text = EVIDENCE_TAG_TEXT[tag];
  return <span className={`badge evidence-tag ${text.tone}`} title={text.help}>{text.label}</span>;
}
