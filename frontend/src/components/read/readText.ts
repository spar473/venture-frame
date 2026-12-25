import type { AlternativeReading, AskFirst, Project, ScreeningBoundsRow, ScreeningRobustness, ScreeningSummaryRow } from "../../api/types";
import { CLASS_TEXT, wordsFor } from "../../productRead";

// Wording and number format for Read. Every value, order, group, class and count comes from
// Python; this file only says it in plain words.

const COUNT = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"];
export const countWord = (n: number): string => COUNT[n] ?? String(n);
export const listWords = (names: readonly string[], join = "and"): string =>
  names.length <= 1 ? names.join("") : `${names.slice(0, -1).join(", ")} ${join} ${names[names.length - 1] ?? ""}`;
export const ordinal = (n: number): string => {
  const tail = n % 100 >= 11 && n % 100 <= 13 ? "th" : ["th", "st", "nd", "rd"][n % 10] ?? "th";
  return `${String(n)}${tail}`;
};

/** The stored limits of a class, on the 0 to 1 scale. */
export interface ClassLimits { lower: number | null; upper: number | null }
export interface ClassMark extends ClassLimits { id: string; name: string }

/** The project's classes as stated, best first in the file, lowest first here. Nothing is classified. */
export function classMarks(project: Project): ClassMark[] {
  const classes = project.sorting?.classes ?? [];
  return classes.map((c, i) => ({ id: c.id, name: CLASS_TEXT[c.id] ?? c.name, lower: c.lower_boundary ?? null,
    upper: classes[i - 1]?.lower_boundary ?? null })).reverse();
}

const points = (value: number): number => Number((value * 100).toPrecision(12)); // 57.499999999999993 is 57.5

/** A preference value as a whole number out of 100. If rounding would carry it over a limit of the
 * class Python gave it, one decimal; if that would too, the last decimal on its own side. */
export function outOf100(value: number, limits: ClassLimits = { lower: null, upper: null }): string {
  const exact = points(value), lower = limits.lower === null ? 0 : points(limits.lower), upper = limits.upper === null ? null : points(limits.upper);
  const fits = (shown: number) => shown >= lower && (upper === null || shown < upper);
  const whole = Math.round(exact);
  if (exact > 0 && whole === 0) return "< 1";
  return fits(whole) ? String(whole) : tenths(value, limits);
}

/** Points to one decimal, for Workings. A number never rounds over a limit of its own class. */
export function tenths(value: number, limits: ClassLimits = { lower: null, upper: null }): string {
  const exact = points(value), lower = limits.lower === null ? 0 : points(limits.lower), upper = limits.upper === null ? null : points(limits.upper);
  const one = Math.round(exact * 10) / 10;
  if (exact > 0 && one === 0) return "< 0.1";
  if (one >= lower && (upper === null || one < upper)) return one.toFixed(1);
  return (upper !== null && one >= upper ? (Math.ceil(upper * 10) - 1) / 10 : Math.ceil(lower * 10) / 10).toFixed(1);
}

/** A share of re-runs as a count out of 100, never rounding a possible outcome to none or all. */
export function reruns(share: number): string {
  if (share > 0 && share < .005) return "fewer than 1";
  if (share < 1 && share >= .995) return "more than 99";
  return String(Math.round(points(share)));
}

export const companyName = (project: Project, id: string): string =>
  wordsFor(project.id).companies[id]?.name ?? project.alternatives.find(a => a.id === id)?.name ?? id;
export const companyAbout = (project: Project, id: string): string =>
  wordsFor(project.id).companies[id]?.about ?? "";
export const ratingName = (project: Project, id: string): string =>
  wordsFor(project.id).ratings[id]?.name ?? project.criteria.find(c => c.id === id)?.name ?? id;
export const partnerName = (project: Project, id: string): string =>
  wordsFor(project.id).partners[id] ?? project.weight_profiles.find(p => p.id === id)?.name ?? id;
export const questionText = (project: Project, item: AskFirst): string =>
  wordsFor(project.id).ratings[item.criterion_id]?.question ?? `What supports the rating for “${ratingName(project, item.criterion_id)}”?`;
/** Why a company misses a must-have; null when it meets them all or they are not checked. */
export function missedText(project: Project, failed: readonly string[]): string | null {
  if (!failed.length) return null;
  return listWords(failed.map(id => wordsFor(project.id).mustHaves[id] ?? `misses the must-have “${project.requirements?.find(r => r.id === id)?.name ?? id}”`));
}

/** The groups Python returned, or the ranks without them. Two that show one number are too close to
 * call as well: more decimals never separate them, in the headline or on the chart. */
export function closeGroups(rows: readonly ScreeningSummaryRow[], groups: ScreeningRobustness["groups"] | null, shown: (id: string) => string): string[][] {
  const out: string[][] = [];
  for (const group of groups?.length ? groups : ranked(rows)) {
    const same = out.filter(earlier => earlier.some(a => group.some(b => shown(a) === shown(b)))), [first] = same;
    if (!first) { out.push([...group]); continue; }
    first.push(...same.slice(1).flat(), ...group);
    for (const merged of same.slice(1)) out.splice(out.indexOf(merged), 1);
  }
  const place = new Map(rows.map((row, index) => [row.alternative_id, index])), at = (id: string | undefined) => place.get(id ?? "") ?? 0;
  for (const group of out) group.sort((a, b) => at(a) - at(b)); // joining keeps the engine's order
  return out.sort((a, b) => at(a[0]) - at(b[0]));
}

/** The shortlist in a sentence or two, from the groups that are too close to call. */
export function shortlistSentence(rows: readonly ScreeningSummaryRow[], groups: ScreeningRobustness["groups"] | null, name: (id: string) => string): string {
  const [leaders = [], next = []] = groups?.length ? groups : ranked(rows);
  if (!leaders.length) return "There are no companies yet.";
  const one = leaders.length === 1;
  if (!one && leaders.length === rows.length) return `${rows.length === 2 ? "Both" : `All ${countWord(rows.length)}`} are too close to call.`;
  const first = one ? `${name(leaders[0] ?? "")} comes first.` : `${listWords(leaders.map(name))} are too close to call for first place.`;
  if (!next.length) return first;
  return `${first} ${next.length === 1 ? `${name(next[0] ?? "")} is next.` : `The next ${countWord(next.length)} are too close to call.`}`;
}
/** Without re-runs only an exact tie is known: Python gives tied companies the same rank. */
function ranked(rows: readonly ScreeningSummaryRow[]): string[][] {
  const out: { rank: number; ids: string[] }[] = [];
  for (const row of rows) {
    const last = out[out.length - 1];
    if (last?.rank === row.rank) last.ids.push(row.alternative_id); else out.push({ rank: row.rank, ids: [row.alternative_id] });
  }
  return out.map(group => group.ids);
}

/** Where one company's place falls in most re-runs. */
export const placeRange = (low: number, high: number, coverage: number): string =>
  `${low === high ? `${ordinal(low)} place` : `Between ${ordinal(low)} and ${ordinal(high)} place`} in at least ${reruns(coverage)} of 100 re-runs.`;

/** While ratings are unknown: what holds however they turn out. `above` is Python's. */
export function settledSentence(project: Project, rows: readonly ScreeningBoundsRow[], id: string): string {
  const above = rows.find(r => r.alternative_id === id)?.above ?? [], below = rows.filter(r => r.above.includes(id)).map(r => r.alternative_id);
  if (rows.length < 2) return "There is no other company to compare it with.";
  const names = (ids: string[]) => listWords(ids.map(other => companyName(project, other)));
  if (!above.length && !below.length) return "The unknown ratings could still put it above or below any of the others.";
  const known = [above.length ? `above ${names(above)}` : "", below.length ? `below ${names(below)}` : ""].filter(Boolean).join(", and ");
  return `Whatever the unknowns turn out to be, it scores ${known}.${above.length + below.length < rows.length - 1 ? " The rest could go either way." : ""}`;
}
/** While ratings are unknown: what knowing them would do for one company. */
export function missingSentence(project: Project, reading: AlternativeReading | undefined, missing: readonly string[]): string {
  const weighted = missing.filter(id => reading?.ratings.some(r => r.criterion_id === id)), names = (ids: readonly string[]) => listWords(ids.map(id => `“${ratingName(project, id)}”`));
  if (!missing.length) return "Its own ratings are all known. The order waits for the other companies.";
  return weighted.length ? `Rating ${names(weighted)} would give one number instead of a range.`
    : `${names(missing)} ${missing.length === 1 ? "is" : "are"} still unknown. That carries no points, but the order waits for it.`;
}

/** The smallest single change of weight that would move this company, in one sentence. */
export function changeSentence(project: Project, row: ScreeningSummaryRow): string {
  const f = row.fragility;
  if (!f) return "The model is too large to look for one here.";
  if (f.status === "tied") return `It is level with ${listWords(f.tied_with.map(id => companyName(project, id)))} now, so any change could move it.`;
  if (f.status === "none" || !f.criterion_id || f.weight_change == null) return "No single change of weight would move it.";
  const n = Math.round(points(f.weight_change)), more = f.direction === "raise" ? "more" : "fewer";
  const amount = n < 1 ? `slightly ${more}` : `${String(n)} ${more}`;
  const move = f.kind === "class"
    ? `move to “${classMarks(project).find(c => c.id === f.class_after_id)?.name ?? f.class_after_id ?? ""}”`
    : `swap places with ${companyName(project, f.other_alternative_id ?? "")}`;
  return `It would ${move} if “${ratingName(project, f.criterion_id)}” carried ${amount} of the 100 points.`;
}
