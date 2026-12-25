import type { Project, ScreeningRobustness, ScreeningSummary } from "../../api/types";
import type { AnalysisContext } from "../../state/analysisContext";
import { useCompanyReruns } from "../../state/useReadSummary";
import { useScreeningRobustness } from "../../state/useScreeningRobustness";
import { companyName, ordinal, partnerName, reruns, tenths } from "../read/readText";
import { CompanyLink, type WorkingLinks } from "./links";

const NOT_CHANCE = "A share of re-runs is not a chance that a company succeeds.";
const places = (low: number, high: number): string => low === high ? ordinal(low) : `${ordinal(low)} to ${ordinal(high)}`;
const count = (share: number): string => share > 0 && share < 1 ? tenths(share, { lower: .001, upper: 1 }) : reruns(share);
const times = (run: ScreeningRobustness): string => run.draws ? `${run.draws.toLocaleString("en-US")} times with small random changes` : "through every combination of the stated changes";

/** One company under every reading of its case and every partner, or of its own project alone. */
function CompanyReruns({ project, context, companyId }: { project: Project; context: AnalysisContext; companyId: string }) {
  const request = useCompanyReruns(project, context, true), name = companyName(project, companyId);
  if (request.status === "loading") return <p role="status">Running it again…</p>;
  if (request.status === "error") return <><p role="alert">{request.message}</p><button type="button" onClick={request.retry}>Try again</button></>;
  const readings = request.result, first = readings[0]?.runs[0]?.run;
  if (!first?.available) return <p role="status">{first?.reason ?? "This model states no uncertainty, so there is nothing to vary."}</p>;
  const several = readings.length > 1;
  return <>
    <p>Each {several ? "reading" : "line"} runs the same model {times(first)}, then counts where {name} comes.</p>
    <div className="table-scroll" role="region" aria-label="Scrollable table" tabIndex={0}><table className="points-table" aria-label={`Re-runs for ${name}`}>
      <thead><tr>{several && <><th scope="col">Reading</th><th scope="col">What moves</th></>}<th scope="col">Partner</th><th scope="col" className="number">First<small>in 100 re-runs</small></th>
        <th scope="col" className="number">Top {first.top_k}<small>in 100 re-runs</small></th><th scope="col">Place<small>in at least {reruns(first.coverage)} of 100</small></th></tr></thead>
      {readings.map(reading => <tbody key={reading.name}>{reading.runs.map(({ profileId, run }, index) => {
        const row = run.rows.find(r => r.alternative_id === companyId);
        return <tr key={profileId} className={profileId === context.resolvedProfileId ? "viewed" : undefined}>
          {several && index === 0 && <><th scope="rowgroup" rowSpan={reading.runs.length}>{reading.name}</th><td rowSpan={reading.runs.length}>{reading.moves}</td></>}
          <th scope="row">{partnerName(project, profileId)}{profileId === context.resolvedProfileId && <small>being viewed</small>}</th>
          {run.available && row ? <><td className="number">{count(row.first.share)}</td><td className="number">{count(row.top_ranks.share)}</td><td>{places(row.rank_low, row.rank_high)}</td></>
            : <td colSpan={3}>{run.reason ?? "Not run."}</td>}
        </tr>;
      })}</tbody>)}
    </table></div>
    <p className="muted small">{several ? "As rated, company claims are held fixed. " : ""}{first.basis} {NOT_CHANCE}</p>
  </>;
}

/** Every company under the partner being viewed, grouped as the engine groups them. */
function ShortlistReruns({ project, context, links }: { project: Project; context: AnalysisContext; links: WorkingLinks }) {
  const request = useScreeningRobustness(project, context, true);
  if (request.status === "loading") return <p role="status">Running it again…</p>;
  if (request.status === "error") return <><p role="alert">{request.message}</p><button type="button" onClick={request.retry}>Try again</button></>;
  const run = request.result, rows = new Map(run.rows.map(r => [r.alternative_id, r]));
  if (!run.available) return <p role="status">{run.reason ?? "This model states no uncertainty, so there is nothing to vary."}</p>;
  return <>
    <p>{partnerName(project, context.resolvedProfileId ?? "")}. The same model is run {times(run)}. Companies are too close to call when the places they usually take overlap, directly or through another company.</p>
    <div className="table-scroll" role="region" aria-label="Scrollable table" tabIndex={0}><table className="points-table" aria-label="Re-runs for every company">
      <thead><tr><th scope="col">Company</th><th scope="col">Place<small>in at least {reruns(run.coverage)} of 100</small></th><th scope="col" className="number">First<small>in 100 re-runs</small></th><th scope="col" className="number">Top {run.top_k}<small>in 100 re-runs</small></th></tr></thead>
      {run.groups.map(group => <tbody key={group.join(" ")}>
        <tr className="points-group"><th scope="rowgroup" colSpan={4}>{group.length > 1 ? "Too close to call" : "On its own"}</th></tr>
        {group.map(id => { const row = rows.get(id); return row && <tr key={id}><th scope="row"><CompanyLink project={project} id={id} onOpen={() => links.reruns(id)}/></th>
          <td>{places(row.rank_low, row.rank_high)}</td><td className="number">{count(row.first.share)}</td><td className="number">{count(row.top_ranks.share)}</td></tr>; })}
      </tbody>)}
    </table></div>
    <p className="muted small">{run.basis} {NOT_CHANCE}</p>
  </>;
}

/** With ratings unknown nothing can be re-run: show which orders the unknowns could still change. */
function OpenOrder({ project, summary, companyId }: { project: Project; summary: ScreeningSummary; companyId: string | undefined }) {
  const rows = new Map((summary.bounds?.rows ?? []).map(r => [r.alternative_id, r]));
  const own = companyId ? rows.get(companyId) : undefined, name = companyId ? companyName(project, companyId) : "";
  return <>
    <p>Re-runs need every rating, and {String(summary.readings?.unknown_ratings ?? 0)} of {String(summary.readings?.total_ratings ?? 0)} are unknown. Each range below runs from every unknown rating at its worst to every one at its best.</p>
    <div className="table-scroll" role="region" aria-label="Scrollable table" tabIndex={0}><table className="points-table" aria-label={own ? `What the unknowns could change for ${name}` : "What the unknowns could change"}>
      <thead><tr><th scope="col">Company</th><th scope="col" className="number">Lowest</th><th scope="col" className="number">Highest</th><th scope="col">{own ? `Beside ${name}` : "Always above"}</th></tr></thead>
      <tbody>{(summary.bounds?.listing_order ?? []).map(id => {
        const row = rows.get(id); if (!row) return null;
        const beside = id === companyId ? "This company" : own?.above.includes(id) ? "Always below it" : companyId && row.above.includes(companyId) ? "Always above it" : "Could go either way";
        return <tr key={id} className={id === companyId ? "viewed" : undefined}><th scope="row">{companyName(project, id)}</th><td className="number">{tenths(row.lower)}</td><td className="number">{tenths(row.upper)}</td>
          <td>{own ? beside : row.above.map(other => companyName(project, other)).join(", ") || "None"}</td></tr>;
      })}</tbody>
    </table></div>
    <p className="muted small">The list is not a ranking. Method: attainable values of an additive value model. They state a preference, not a chance of success.</p>
  </>;
}

export function RerunsPage({ project, context, summary, companyId, links }: {
  project: Project; context: AnalysisContext; summary: ScreeningSummary; companyId: string | undefined; links: WorkingLinks;
}) {
  if (summary.bounds?.status === "available") return <OpenOrder project={project} summary={summary} companyId={companyId}/>;
  return companyId ? <CompanyReruns project={project} context={context} companyId={companyId}/> : <ShortlistReruns project={project} context={context} links={links}/>;
}
