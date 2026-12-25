import type { Project, ScreeningRobustness, ScreeningSummary } from "../../api/types";
import { classMarks, companyName, missedText, outOf100, shortlistSentence } from "./readText";
import { PositionChart, type PositionGroup, type PositionRow } from "./PositionChart";

export interface ReadLinks {
  company: (id: string) => string;
  /** Behind the page: the points, the re-runs, the change of weight and the sources it rests on. */
  points: string;
  reruns: string;
  weight: (companyId: string, criterionId: string) => string;
  source: (companyId: string, criterionId: string) => string;
}

export const PREFERENCE = "It is a preference, not a chance of success.";

/** Chart rows in the engine's order: its linked groups when it ran re-runs, else one row each. */
export function positionGroups(project: Project, summary: ScreeningSummary, groups: ScreeningRobustness["groups"] | null, href: (id: string) => string): PositionGroup[] {
  const marks = classMarks(project);
  if (summary.bounds?.status === "available") {
    const bounds = new Map(summary.bounds.rows.map(row => [row.alternative_id, row]));
    return summary.bounds.listing_order.flatMap(id => {
      const row = bounds.get(id);
      return row ? [{ close: false, rows: [{ id, name: companyName(project, id), href: href(id), at: { lower: row.lower, upper: row.upper },
        shown: `${outOf100(row.lower)} to ${outOf100(row.upper)}`, note: `${String(row.missing_criteria.length)} unknown` }] }] : [];
    });
  }
  const groupOf = new Map((groups ?? []).flatMap((group, index) => group.map(id => [id, index] as const)));
  const rows = summary.rows.map(row => ({ row, shown: outOf100(row.value, marks.find(c => c.id === row.class_id)), group: groupOf.get(row.alternative_id) }));
  const out: (PositionGroup & { group: number | undefined })[] = [];
  for (const { row, shown, group } of rows) {
    // Two companies that show one number are never told apart by more decimals.
    const same = rows.some(other => other.row !== row && other.shown === shown && (group === undefined || other.group !== group));
    const drawn: PositionRow = { id: row.alternative_id, name: companyName(project, row.alternative_id), href: href(row.alternative_id),
      at: { value: row.value }, shown, missed: missedText(project, row), note: same ? "too close to call" : null };
    const last = out[out.length - 1];
    if (last && group !== undefined && last.group === group) { last.rows.push(drawn); last.close = true; }
    else out.push({ rows: [drawn], close: false, group });
  }
  return out;
}

export function ShortlistPage({ project, summary, robustness, links }: {
  project: Project; summary: ScreeningSummary; robustness: ScreeningRobustness | null; links: ReadLinks;
}) {
  const unknown = summary.readings?.unknown_ratings ?? 0, noOrder = summary.bounds?.status === "available";
  const groups = robustness?.available ? robustness.groups : null;
  return <>
    <h1 tabIndex={-1}>{noOrder ? `No order yet: ${String(unknown)} of ${String(summary.readings?.total_ratings ?? 0)} ratings are unknown.`
      : shortlistSentence(summary.rows, groups, id => companyName(project, id))}</h1>
    <p className="read-lead">{noOrder ? "Each bar runs from the lowest to the highest fit with this partner that is still possible, out of 100. Bars are not ranked."
      : "Each dot is fit with this partner, out of 100. A hollow dot misses a must-have."} {PREFERENCE}</p>
    <PositionChart label="Shortlist" classes={classMarks(project)} groups={positionGroups(project, summary, groups, links.company)}/>
    <p className="read-links"><a href={links.points}>See how these were worked out</a>
      {(noOrder || groups?.some(g => g.length > 1)) && <a href={links.reruns}>{noOrder ? "See what the unknowns could change" : "See why some are too close to call"}</a>}</p>
  </>;
}
