import type { Project } from "../../api/types";
import { VENTURE_CASES, VENTURE_CHOSEN_FOR } from "../../product";
import { EXAMPLE_DECISION_NOTE } from "../../productRead";
import type { DecisionState } from "../DecisionRecordPanel";
import { companyName } from "./readText";
import { PREFERENCE, type ReadLinks } from "./ShortlistPage";

const longDate = (day: string): string => {
  const at = new Date(`${day}T00:00:00`);
  return Number.isNaN(at.getTime()) ? day : at.toLocaleDateString("en-NZ", { day: "numeric", month: "long", year: "numeric" });
};

/** The recorded decision in plain words. A record is a file its owner keeps, so the page knows only
 * one opened or exported in this session, or the one a bundled example ships. Its own text stays in the record, one link away. */
export function DecisionPage({ project, state, links }: { project: Project; state: DecisionState; links: ReadLinks }) {
  if (state.status === "loading") return <p role="status">Loading…</p>;
  if (state.status === "error") return <><h1 tabIndex={-1}>The decision could not be read</h1>
    <p role="alert">Its record could not be checked. <button type="button" onClick={state.retry}>Try again</button></p></>;
  if (state.status === "none") return <>
    <h1 tabIndex={-1}>No decision recorded yet</h1>
    <p className="read-lead">A decision is kept as a file of your own. One recorded earlier shows here once you open it.</p>
    <p>Fit with a partner can inform a decision. {PREFERENCE}</p>
    <p className="read-links"><a href={links.decision}>Record or open a decision</a></p>
  </>;
  const { recorded } = state, { decision } = recorded.record;
  const chosen = "chosen_alternative_id" in decision ? decision.chosen_alternative_id : decision.selected_alternative_id;
  const open = decision.unresolved_assumptions.length, triggers = decision.review_triggers.length;
  return <>
    <h1 tabIndex={-1}>{chosen ? `${companyName(project, chosen)} was chosen${VENTURE_CASES.includes(project.id) ? ` for ${VENTURE_CHOSEN_FOR}` : ""}` : "The decision was put off"}</h1>
    {recorded.fromExample && <p>{EXAMPLE_DECISION_NOTE}</p>}
    <p className="read-lead">Decided on {longDate(decision.date)} by {decision.owner}.</p>
    {recorded.fromExample && <p>This record came with the example. It is not one of yours.</p>}
    {!chosen && <p>No company was chosen.</p>}
    {!recorded.current_project_matches && <p>The model has changed since, so this decision rests on an earlier version of it.</p>}
    <p>{open ? `${String(open)} ${open === 1 ? "assumption was" : "assumptions were"} still open.` : "No open assumptions were noted."} {triggers
      ? `${String(triggers)} ${triggers === 1 ? "event" : "events"} would reopen it.` : "Nothing was noted that would reopen it."}</p>
    <p>Fit with a partner can inform a decision. {PREFERENCE}</p>
    <p className="read-links"><a href={links.decision}>Read the reasons in the full record</a></p>
  </>;
}
