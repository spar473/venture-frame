import type { EvidenceTag } from "../../api/types";
import { READ_TAG_TEXT } from "../../productRead";

/** What a rating rests on, by shape as well as colour. */
export function EvidenceMark({ tag, labelled = true }: { tag: EvidenceTag; labelled?: boolean }) {
  const label = READ_TAG_TEXT[tag];
  return <svg className={`evidence-mark ${tag}`} viewBox="0 0 14 14" {...(labelled ? { role: "img", "aria-label": label } : { "aria-hidden": true })}>
    {tag === "independent" ? <circle cx="7" cy="7" r="5.5"/>
      : tag === "self_reported" ? <path d="M7 1.2 13 12.4H1Z"/>
        : tag === "judgement" ? <circle className="open" cx="7" cy="7" r="4.6"/>
          : tag === "unreviewed" ? <path className="open" d="M7 1.6 12.4 7 7 12.4 1.6 7Z"/>
            : tag === "differs" ? <path className="open" d="M2.5 2.5l9 9M11.5 2.5l-9 9"/>
              : <path className="open" d="M2 7h10"/>}
  </svg>;
}
