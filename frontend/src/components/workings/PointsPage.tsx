import type { Earned, Project, ScreeningSummary } from "../../api/types";
import { EvidenceMark } from "../read/EvidenceMark";
import { classMarks, companyName, partnerName, ratingName, tenths, type ClassLimits } from "../read/readText";
import { CompanyLink, type WorkingLinks } from "./links";

/** Points earned: one number, or the range the unknown ratings leave open. */
const earned = (part: Earned, limits?: ClassLimits): string =>
  part.lower === part.upper ? tenths(part.lower, limits) : `${tenths(part.lower)} to ${tenths(part.upper)}`;

function measurement(project: Project, companyId: string, criterionId: string): string {
  const value = project.performances.find(p => p.alternative_id === companyId && p.criterion_id === criterionId)?.value;
  const unit = project.criteria.find(c => c.id === criterionId)?.scale?.unit ?? "";
  return value === undefined ? "Unknown" : `${typeof value === "number" ? String(Number(value.toPrecision(12))) : value}${unit && ` ${unit}`}`;
}

/** The track is as long as the points on offer, so a long empty bar is a weighty rating that earned little. */
function PointsBar({ part, longest }: { part: Earned; longest: number }) {
  const share = (value: number) => `${String(part.available ? value / part.available * 100 : 0)}%`;
  return <span className="points-bar" aria-hidden="true" style={{ width: `${String(part.available / longest * 100)}%` }}>
    <i style={{ width: share(part.lower) }}/>{part.upper > part.lower && <i className="open" style={{ width: share(part.upper - part.lower) }}/>}
  </span>;
}

const METHOD = "Method: an additive value model with swing weights. Points are the overall value times 100, rounded to one decimal, so a column may miss its total by 0.1. They state a preference, not a chance of success.";

/** How one company's number was worked out: points earned out of points available, rating by rating. */
export function CompanyPoints({ project, summary, profileId, companyId, links }: {
  project: Project; summary: ScreeningSummary; profileId: string; companyId: string; links: WorkingLinks;
}) {
  const reading = summary.readings?.alternatives.find(r => r.alternative_id === companyId);
  const row = summary.rows.find(r => r.alternative_id === companyId), bounds = summary.bounds?.rows.find(r => r.alternative_id === companyId);
  const name = companyName(project, companyId);
  if (!reading || (!row && !bounds)) return <p role="status">These points could not be worked out.</p>;
  const parent = new Map(project.criteria.map(c => [c.id, c.parent_id ?? null]));
  const top = (id: string): string => { let at = id, up = parent.get(at) ?? null; while (up) { at = up; up = parent.get(at) ?? null; } return at; };
  const longest = Math.max(...reading.ratings.map(r => r.available));
  const total = row ? tenths(row.value, classMarks(project).find(c => c.id === row.class_id)) : bounds ? `${tenths(bounds.lower)} to ${tenths(bounds.upper)}` : "";
  const hasEvidence = summary.readings?.evidence_used ?? false;
  return <>
    <p>{partnerName(project, profileId)}. Each line is worth more or less because this partner said so. {name} earned <strong>{total} of 100 points</strong>
      {reading.unknown > 0 && ", depending on what its unknown ratings turn out to be"}.</p>
    <div className="table-scroll" role="region" aria-label="Scrollable table" tabIndex={0}><table className="points-table" aria-label={`Points for ${name}`}>
      <thead><tr><th scope="col">Rated on</th><th scope="col">What was found</th><th scope="col" className="points-draw">Earned out of available</th><th scope="col" className="number">Points</th><th scope="col">Look closer</th></tr></thead>
      {reading.groups.map(group => <tbody key={group.criterion_id}>
        <tr className="points-group"><th scope="rowgroup" colSpan={2}>{project.criteria.find(c => c.id === group.criterion_id)?.name}</th><td className="points-draw"/>
          <td className="number">{earned(group)} of {tenths(group.available)}</td><td/></tr>
        {reading.ratings.filter(r => top(r.criterion_id) === group.criterion_id).map(r => {
          const rated = ratingName(project, r.criterion_id);
          return <tr key={r.criterion_id}><th scope="row">{rated}</th><td>{r.tag && <><EvidenceMark tag={r.tag}/> </>}{measurement(project, companyId, r.criterion_id)}</td>
            <td className="points-draw"><PointsBar part={r} longest={longest}/></td><td className="number">{earned(r)} of {tenths(r.available)}</td>
            <td className="points-links">{hasEvidence && <button type="button" className="link" aria-label={`Sources for ${rated}`} onClick={() => links.source(companyId, r.criterion_id)}>Sources</button>}
              <button type="button" className="link" aria-label={`Change the weight of ${rated}`} onClick={() => links.weight(companyId, r.criterion_id)}>Weight</button></td></tr>;
        })}
      </tbody>)}
    </table></div>
    <p className="muted small">{METHOD} A rating that carries no weight under this partner is not listed.</p>
  </>;
}

/** The whole shortlist: where each company's points come from, one column for each part of the model. */
export function ShortlistPoints({ project, summary, profileId, links }: { project: Project; summary: ScreeningSummary; profileId: string; links: WorkingLinks }) {
  const readings = summary.readings?.alternatives ?? [], groups = readings[0]?.groups ?? [];
  const byId = new Map(readings.map(r => [r.alternative_id, r]));
  const order = summary.rows.length ? summary.rows.map(r => ({ id: r.alternative_id, total: tenths(r.value, classMarks(project).find(c => c.id === r.class_id)) }))
    : (summary.bounds?.listing_order ?? []).map(id => { const b = summary.bounds?.rows.find(r => r.alternative_id === id); return { id, total: b ? `${tenths(b.lower)} to ${tenths(b.upper)}` : "" }; });
  return <>
    <p>{partnerName(project, profileId)}. Each company earns points on the same lines, and the points add up to its number out of 100. Open a company to see every line.</p>
    <div className="table-scroll" role="region" aria-label="Scrollable table" tabIndex={0}><table className="points-table" aria-label="Points for every company">
      <thead><tr><th scope="col">Company</th>{groups.map(g => <th key={g.criterion_id} scope="col" className="number">{project.criteria.find(c => c.id === g.criterion_id)?.name}<small>out of {tenths(g.available)}</small></th>)}<th scope="col" className="number">Total<small>out of 100</small></th></tr></thead>
      <tbody>{order.map(({ id, total }) => <tr key={id}><th scope="row"><CompanyLink project={project} id={id} onOpen={() => links.points(id)}/></th>
        {(byId.get(id)?.groups ?? []).map(g => <td key={g.criterion_id} className="number">{earned(g)}</td>)}<td className="number"><strong>{total}</strong></td></tr>)}</tbody>
    </table></div>
    <p className="muted small">{METHOD}</p>
  </>;
}
