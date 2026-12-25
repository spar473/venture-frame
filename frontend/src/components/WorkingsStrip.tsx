import type { Place } from "../state/navigation";

/** The dark strip that marks Workings: a reader is behind the pages, and nothing here changes them. */
export function WorkingsStrip({ from, onBack }: { from: Place | undefined; onBack: () => void }) {
  return <section className="workings-strip" aria-label="Workings">
    <strong>Workings</strong>
    <span>Why the results say what they say. Nothing here changes the project.</span>
    {from && <button type="button" onClick={onBack}>← Back to Edit</button>}
  </section>;
}
