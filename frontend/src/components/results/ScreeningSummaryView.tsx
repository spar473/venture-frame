import type { BoundsRow, Project, ScreeningSummary, ScreeningSummaryRow } from "../../api/types";
import { useIsAnalystView } from "../../state/editorViewContext";
import { CompanyName, companyRow, ratingExplanation, useCompanyExploration } from "../companyExploration";
import type { StudyEvidenceOffer } from "../CompanyExplorer";
import { Caveat, InfoDisclosure } from "../InfoDisclosure";
import { RatingHint } from "../RatingHint";
import { closestChangeExact, closestChangePlain, POINTS_NOTE, type ChangeNames } from "./closestChange";
import { displayNumber } from "./numberDisplay";
import { BandsLead, bandLayout, DecisionConfidence, groupMarkers, RankCell, type BandsRequest } from "./RobustnessBands";
import { ValueText } from "./ValueText";

const COLUMN_LABELS: Record<ScreeningSummary["columns"][number]["column"], string> = {
  classes: "Class", requirements: "Requirements", fragility: "Closest change", open_questions: "Open questions",
};

/** Where the open-question counts come from: the request this view's data was fetched with. */
export interface QuestionSource {
  /** True when the summary was requested with an evidence dossier. */
  dossier: boolean;
  /** The bundled study's evidence, when it can be loaded in one step. */
  offer?: StudyEvidenceOffer | null;
}

function requirementsText(row: ScreeningSummaryRow, names: Record<string, string>): string {
  const r = row.requirements;
  if (!r) return "";
  const list = (ids: string[]) => ids.map((id) => names[id] ?? id).join(", ");
  if (r.status === "fail") return `Fails: ${list(r.failed)}`;
  if (r.status === "unknown") return `Unknown: ${list(r.unknown)}`;
  return "Meets all";
}

function QuestionsHeader({ source }: { source: QuestionSource }) {
  return <>Open questions <span className="column-source">({source.dossier ? "model and evidence dossier" : "model only"})</span>
    <InfoDisclosure label="About the open-question counts">Counts follow the Open Questions tab.{" "}
      {source.dossier ? "They include outdated, disputed and unreviewed claims from the loaded evidence dossier."
        : <>Load the study's evidence to include outdated, disputed and unreviewed claims.{source.offer && <> <button type="button" className="link" onClick={source.offer.load}>Load the study's evidence</button></>}</>}
    </InfoDisclosure></>;
}

/** The engine's screening summary as a table: one row per alternative, nothing computed here. */
export function ScreeningSummaryView({ summary, project, hideOpenQuestions = false, questions = { dossier: false }, bands }: {
  summary: ScreeningSummary; project: Project; hideOpenQuestions?: boolean; questions?: QuestionSource;
  /** Rank ranges for the same revision, profile and scenario; omitted where they do not apply. */
  bands?: BandsRequest;
}) {
  const exploration = useCompanyExploration();
  const analyst = useIsAnalystView();
  if (summary.status === "unavailable") return <>
    <p role="status" aria-label="Screening summary unavailable">{summary.bounds?.status === "available" ? unknownLead(summary) : summary.reason}</p>
    {summary.bounds && <IncompleteScreening summary={summary} project={project}/>}
  </>;
  const names: ChangeNames = {
    alternatives: Object.fromEntries(project.alternatives.map((a) => [a.id, a.name])),
    classes: Object.fromEntries((project.sorting?.classes ?? []).map((c) => [c.id, c.name])),
  };
  const requirementNames = Object.fromEntries((project.requirements ?? []).map((r) => [r.id, r.name]));
  const shown = new Set(summary.columns.filter((c) => c.available && !(hideOpenQuestions && c.column === "open_questions")).map((c) => c.column));
  const absent = summary.columns.filter((c) => !c.available && !(hideOpenQuestions && c.column === "open_questions"));
  const closestChange = analyst ? closestChangePlain : closestChangeExact;
  const layout = bandLayout(bands);
  const markers = groupMarkers(summary.rows.map((row) => row.alternative_id), layout, names.alternatives);
  return <div className="screening-summary">
    <BandsLead request={bands} layout={layout} names={names.alternatives}/>
    <div className="table-scroll" tabIndex={0}>
      <table className="grid" aria-label="Screening summary">
        <thead><tr>
          <th scope="col">{layout ? "Rank (range)" : "Rank"}</th><th scope="col">Alternative</th><th scope="col">Overall value</th>
          {shown.has("classes") && <th scope="col">Class (margin)</th>}
          {shown.has("requirements") && <th scope="col">Requirements</th>}
          <th scope="col">Largest contributions</th>
          {shown.has("fragility") && <th scope="col" title={summary.fragility_definition}>Closest change</th>}
          {shown.has("open_questions") && <th scope="col" aria-label={`Open questions (${questions.dossier ? "model and evidence dossier" : "model only"})`}><QuestionsHeader source={questions}/></th>}
        </tr></thead>
        <tbody>{summary.rows.map((row) => <tr key={row.alternative_id} {...companyRow(exploration, row.alternative_id)}>
          <RankCell id={row.alternative_id} rank={row.rank} layout={layout} marker={markers.get(row.alternative_id)}/>
          <th scope="row"><CompanyName id={row.alternative_id}>{row.name}</CompanyName></th>
          <td><ValueText value={row.value}/></td>
          {shown.has("classes") && <td>{row.class_name}{row.margin != null && <> (<ValueText value={row.margin}/>)</>}</td>}
          {shown.has("requirements") && <td data-requirements={row.requirements?.status}>{requirementsText(row, requirementNames)}</td>}
          <td>{row.drivers.length ? row.drivers.map((driver, index) => <span className="summary-driver" key={driver.criterion_id}><RatingHint
            text={ratingExplanation(project, row.alternative_id, driver.criterion_id, driver.contribution)}>{driver.name} <ValueText value={driver.contribution}/>{index < row.drivers.length - 1 ? ";" : ""}</RatingHint>{index < row.drivers.length - 1 ? " " : ""}</span>) : "none"}</td>
          {shown.has("fragility") && <td>{row.fragility ? closestChange(row.fragility, names) : ""}</td>}
          {shown.has("open_questions") && <td>{row.open_questions}</td>}
        </tr>)}</tbody>
      </table>
    </div>
    {analyst && shown.has("fragility") && <p className="muted small summary-note">{POINTS_NOTE}</p>}
    <DecisionConfidence layout={layout} names={names.alternatives}/>
    <Caveat id="screening" caption="Preference values under this profile; not probabilities or predictions.">{summary.label} {summary.fragility_definition}
      {!hideOpenQuestions && summary.project_open_questions ? ` ${String(summary.project_open_questions)} open question(s) concern the whole project.` : ""}</Caveat>
    {absent.length > 0 && <p className="muted small" aria-label="Summary columns not shown">Not shown: {absent.map((c) => `${COLUMN_LABELS[c.column]} (${c.reason})`).join("; ")}</p>}
    <AnalystAssessments project={project}/>
  </div>;
}

function IncompleteScreening({ summary, project }: { summary: ScreeningSummary; project: Project }) {
  const bounds = summary.bounds;
  if (!bounds) return null;
  if (bounds.status !== "available") return <p>{bounds.reason}</p>;
  const criteria = Object.fromEntries(project.criteria.map(node => [node.id, node.name]));
  const names = Object.fromEntries(project.alternatives.map(a => [a.id, a.name]));
  // The engine's listing order (highest lowest-attainable score first); nothing is sorted here.
  const byId = new Map(bounds.rows.map(row => [row.alternative_id, row]));
  const rows = bounds.listing_order.length ? bounds.listing_order.flatMap(id => byId.get(id) ?? []) : bounds.rows;
  return <section aria-label="Screening with unknown ratings">
    <h4>Screening with unknown ratings</h4>
    <p>{bounds.basis}</p>
    <RangeChart rows={rows}/>
    <p className="muted small">Listed by the lowest score each can reach, highest first. A listing order, not a rank.</p>
    <div className="table-scroll" tabIndex={0}><table className="grid" aria-label="Attainable score ranges">
      <thead><tr><th>Alternative</th><th>Attainable score range</th><th>Entered ratings</th><th>Covered weight</th><th>Unknown criteria</th><th>Guaranteed above</th></tr></thead>
      <tbody>{rows.map(row => <tr key={row.alternative_id}>
        <th scope="row">{row.name}</th><td><ValueText value={row.lower}/> to <ValueText value={row.upper}/></td>
        <td>{row.rated_cells}/{row.total_cells}</td><td>{(row.covered_weight * 100).toFixed(1)}%</td>
        <td>{row.missing_criteria.map(id => criteria[id] ?? id).join(", ") || "None"}</td>
        <td>{row.above.map(id => names[id] ?? id).join(", ") || "None certified"}</td>
      </tr>)}</tbody>
    </table></div>
    <AnalystAssessments project={project}/>
  </section>;
}

/** The lead when the only gaps are unknown ratings: say why there is no order, not that something broke. */
function unknownLead(summary: ScreeningSummary): string {
  const unknown = summary.issue_codes.filter(code => code === "MISSING_MEASUREMENT").length;
  return `No single order yet: ${unknown === 1 ? "one rating is" : `${String(unknown)} ratings are`} unknown, so each alternative is shown as the range of scores it can reach.`;
}

const CHART = { width: 640, label: 220, row: 26, top: 22, ticks: [0, 0.25, 0.5, 0.75, 1] };

/** The engine's attainable ranges drawn on the full 0–1 value scale, in the engine's row order.
 * Drawing only: no midpoint, order or overlap is computed here. */
function RangeChart({ rows }: { rows: BoundsRow[] }) {
  const plot = CHART.width - CHART.label - 16;
  const x = (value: number) => CHART.label + value * plot;
  const height = CHART.top + rows.length * CHART.row + 8;
  return <figure className="range-chart">
    <svg viewBox={`0 0 ${String(CHART.width)} ${String(height)}`} role="img"
      aria-label={`Attainable score ranges on the 0 to 1 value scale: ${rows.map(row => `${row.name} ${displayNumber(row.lower)} to ${displayNumber(row.upper)}`).join("; ")}`}>
      {CHART.ticks.map(tick => <g key={tick}>
        <line className="range-grid" x1={x(tick)} x2={x(tick)} y1={CHART.top - 6} y2={height - 6}/>
        <text className="range-tick" x={x(tick)} y={12} textAnchor="middle">{tick.toFixed(2)}</text>
      </g>)}
      {rows.map((row, index) => {
        const y = CHART.top + index * CHART.row + CHART.row / 2;
        return <g key={row.alternative_id}>
          <text className="range-name" x={CHART.label - 10} y={y + 4} textAnchor="end">{row.name}</text>
          <line className="range-bar" x1={x(row.lower)} x2={x(row.upper)} y1={y} y2={y}/>
          <line className="range-end" x1={x(row.lower)} x2={x(row.lower)} y1={y - 6} y2={y + 6}/>
          <line className="range-end" x1={x(row.upper)} x2={x(row.upper)} y1={y - 6} y2={y + 6}/>
        </g>;
      })}
    </svg>
    <figcaption className="muted small">Each bar runs from the lowest to the highest score the alternative can reach as its unknown ratings vary. Overlapping bars are not separated; do not rank by bar centres.</figcaption>
  </figure>;
}

function AnalystAssessments({ project }: { project: Project }) {
  return <>{project.alternatives.map(alternative => {
      const raw: unknown = alternative.metadata.screening;
      if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
      const assessment = raw as Record<string, unknown>;
      const fields: [string, string][] = [["thesis", "Commercial thesis"], ["evidence", "Published evidence"], ["risk", "Main falsifier"], ["action", "Proposed diligence action"], ["request", "Evidence to request"]];
      return <article className="analyst-brief" key={alternative.id} aria-label={`${alternative.name} analyst assessment`}>
        <h4>{alternative.name}</h4>
        {fields.map(([field, label]) => typeof assessment[field] === "string" ? <p key={field}><strong>{label}:</strong> {assessment[field]}</p> : null)}
      </article>;
    })}</>;
}
