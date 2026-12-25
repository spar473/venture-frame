import type { Project, ScreeningRobustness, ScreeningSummary } from "../../api/types";
import { classMarks, closeGroups, companyName, missedText, outOf100, shortlistSentence } from "./readText";
import { PositionChart, type PositionGroup, type PositionRow } from "./PositionChart";

export interface ReadLinks {
  company: (id: string) => string;
  /** Behind the page: the points, the re-runs, the change of weight and the sources it rests on. */
  points: string;
  questions: string;
  decision: string;
  reruns: string;
  weight: (companyId: string, criterionId: string) => string;
  source: (companyId: string, criterionId: string) => string;
}

export const PREFERENCE = "It is a preference, not a chance of success.";

const shownRow = (project: Project, row: ScreeningSummary["rows"][number]): string => outOf100(row.value, classMarks(project).find(c => c.id === row.class_id));

/** The groups that are too close to call, as the headline and the chart both read them. */
export function readGroups(project: Project, summary: ScreeningSummary, groups: ScreeningRobustness["groups"] | null): string[][] {
  const shown = new Map(summary.rows.map(row => [row.alternative_id, shownRow(project, row)]));
  return closeGroups(summary.rows, groups, id => shown.get(id) ?? id);
}

/** Chart rows in the engine's order, one block for each group that is too close to call. */
export function positionGroups(project: Project, summary: ScreeningSummary, groups: ScreeningRobustness["groups"] | null, href: (id: string) => string): PositionGroup[] {
  const marks = classMarks(project);
  if (summary.bounds?.status === "available") {
    const bounds = new Map(summary.bounds.rows.map(row => [row.alternative_id, row]));
    const failed = new Map((summary.readings?.alternatives ?? []).map(r => [r.alternative_id, r.failed_requirements]));
    return summary.bounds.listing_order.flatMap(id => {
      const row = bounds.get(id); if (!row) return [];
      const known = row.lower === row.upper, missing = row.missing_criteria.length;
      return [{ close: false, rows: [{ id, name: companyName(project, id), href: href(id), at: known ? { value: row.lower } : { lower: row.lower, upper: row.upper },
        shown: known ? outOf100(row.lower) : `${outOf100(row.lower)} to ${outOf100(row.upper)}`, missed: missedText(project, failed.get(id) ?? []),
        note: missing ? `${String(missing)} unknown` : null }] }];
    });
  }
  const group = new Map(readGroups(project, summary, groups).flatMap(ids => ids.map(id => [id, ids] as const)));
  const out: (PositionGroup & { ids: string[] | undefined })[] = [];
  for (const row of summary.rows) {
    const id = row.alternative_id, ids = group.get(id), last = out[out.length - 1];
    const drawn: PositionRow = { id, name: companyName(project, id), href: href(id), at: { value: row.value }, shown: shownRow(project, row),
      missed: missedText(project, row.requirements?.failed ?? []), classId: marks.some(c => c.id === row.class_id) ? row.class_id ?? null : null };
    if (last && ids && last.ids === ids) last.rows.push(drawn); else out.push({ rows: [drawn], close: (ids?.length ?? 1) > 1, ids });
  }
  return out;
}

/** Why there is no order, counting only what is missing. */
function unknownHeadline(summary: ScreeningSummary): string {
  const { unknown_ratings: unknown = 0, total_ratings: total = 0, unknown_unweighted: other = 0 } = summary.readings ?? {};
  return unknown ? `No order yet: ${String(unknown)} of ${String(total)} ratings ${unknown === 1 ? "is" : "are"} unknown.`
    : `No order yet: ${String(other)} ${other === 1 ? "fact that carries no points is" : "facts that carry no points are"} unknown.`;
}

export function ShortlistPage({ project, summary, robustness, links }: {
  project: Project; summary: ScreeningSummary; robustness: ScreeningRobustness | null; links: ReadLinks;
}) {
  const noOrder = summary.bounds?.status === "available";
  const groups = robustness?.available ? robustness.groups : null;
  return <>
    <h1 tabIndex={-1}>{noOrder ? unknownHeadline(summary) : shortlistSentence(summary.rows, readGroups(project, summary, groups), id => companyName(project, id))}</h1>
    <p className="read-lead">{noOrder ? "Each bar runs from the lowest to the highest fit with this partner that is still possible, out of 100. Bars are not ranked."
      : "Each dot is fit with this partner, out of 100. A hollow dot misses a must-have."} {PREFERENCE}</p>
    <PositionChart label="Shortlist" classes={classMarks(project)} groups={positionGroups(project, summary, groups, links.company)}/>
    <p className="read-links"><a href={links.points}>See how these were worked out</a>
      {(noOrder || groups?.some(g => g.length > 1)) && <a href={links.reruns}>{noOrder ? "See what the unknowns could change" : "See why some are too close to call"}</a>}</p>
  </>;
}
