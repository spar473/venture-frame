import type { Project } from "../api/types";
import type { Place } from "../state/navigation";
import { companyName } from "./read/readText";

/** The dark strip that marks Workings: a reader is behind the pages, and nothing here changes them. */
export function WorkingsStrip({ project, from, onBack }: { project: Project; from: Place | undefined; onBack: () => void }) {
  const page = !from ? null : from.layer === "edit" ? "Edit" : from.page === "company" && from.item ? companyName(project, from.item) : from.page === "questions" ? "the questions" : from.page === "decision" ? "the decision" : "the shortlist";
  return <section className="workings-strip" aria-label="Workings">
    <strong>Workings</strong>
    <span>{page && from?.layer === "read" ? `You are looking behind ${page}.` : "Why the results say what they say."} Nothing here changes the project.</span>
    {page && <button type="button" onClick={onBack}>← Back to {page}</button>}
  </section>;
}
