import type { AlternativeReading, EvidenceTag, Project, ScreeningRobustness, ScreeningSummary } from "../../api/types";
import type { AnalysisContext } from "../../state/analysisContext";
import { useCaseReadings } from "../../state/useReadSummary";
import { CASE_READINGS, READ_TAG_TEXT } from "../../productRead";
import { EvidenceMark } from "./EvidenceMark";
import { PositionChart } from "./PositionChart";
import { changeSentence, classMarks, companyAbout, companyName, missingSentence, outOf100, placeRange, questionText, ratingName, reruns, settledSentence } from "./readText";
import { positionGroups, PREFERENCE, readGroups, type ReadLinks } from "./ShortlistPage";

const hasCases = (project: Project): boolean => project.id in CASE_READINGS;
const TAGS = Object.keys(READ_TAG_TEXT) as EvidenceTag[];

/** What the ratings rest on, grouped as the project groups them. */
function RestsOn({ project, reading, evidenceUsed, links }: { project: Project; reading: AlternativeReading; evidenceUsed: boolean; links: ReadLinks }) {
  const parent = new Map(project.criteria.map(c => [c.id, c.parent_id ?? null]));
  const top = (id: string): string => { let at = id, up = parent.get(at) ?? null; while (up) { at = up; up = parent.get(at) ?? null; } return at; };
  const groups = [...new Set(reading.ratings.map(r => top(r.criterion_id)))];
  const facts = [`${String(reading.ratings.length)} ratings.`, reading.unknown ? `${String(reading.unknown)} unknown.` : "",
    reading.outdated ? `${String(reading.outdated)} rest on an old source.` : "", evidenceUsed ? "" : "No evidence is attached, so what they rest on is not known."].filter(Boolean);
  return <section className="read-rests" aria-labelledby="read-rests"><h2 id="read-rests">What the ratings rest on</h2>
    <p>{facts.join(" ")}</p>
    {evidenceUsed && <>
      <ul className="evidence-key">{TAGS.filter(tag => reading.tag_counts[tag]).map(tag => <li key={tag}><EvidenceMark tag={tag} labelled={false}/> {READ_TAG_TEXT[tag]} <b>{reading.tag_counts[tag]}</b></li>)}</ul>
      <div className="evidence-groups">{groups.map(group => <div key={group}>
        <h3>{project.criteria.find(c => c.id === group)?.name}</h3>
        <ul>{reading.ratings.filter(r => top(r.criterion_id) === group).map(r => <li key={r.criterion_id}>{r.tag && <EvidenceMark tag={r.tag}/>} <a href={links.source(reading.alternative_id, r.criterion_id)}>{ratingName(project, r.criterion_id)}</a></li>)}</ul>
      </div>)}</div>
    </>}
  </section>;
}

export function CompanyPage({ project, context, companyId, summary, robustness, links }: {
  project: Project; context: AnalysisContext; companyId: string; summary: ScreeningSummary;
  robustness: { status: "loading" } | { status: "error"; retry: () => void } | { status: "ready"; result: ScreeningRobustness }; links: ReadLinks;
}) {
  const row = summary.rows.find(r => r.alternative_id === companyId);
  const bounds = summary.bounds?.rows.find(r => r.alternative_id === companyId);
  const reading = summary.readings?.alternatives.find(r => r.alternative_id === companyId);
  const run = robustness.status === "ready" && robustness.result.available ? robustness.result : null;
  const ran = run?.rows.find(r => r.alternative_id === companyId);
  const first = row?.rank === 1, alone = first && readGroups(project, summary, run?.groups ?? null)[0]?.length === 1;
  const cases = useCaseReadings(project, context, companyId, first && ran !== undefined);
  const waiting = robustness.status === "loading" || (first && ran !== undefined && hasCases(project) && cases.status === "loading");
  const three = cases.status === "ready" ? cases.result : null;
  const name = companyName(project, companyId), about = companyAbout(project, companyId);
  const shown = row && outOf100(row.value, classMarks(project).find(c => c.id === row.class_id));
  return <>
    <h1 tabIndex={-1}>{name}</h1>
    {about && <p className="read-lead">{about}</p>}
    <section aria-labelledby="read-stands"><h2 id="read-stands">Where it stands</h2>
      <p>Fit with this partner, out of 100. {PREFERENCE}</p>
      <PositionChart label="Where it stands" marked={companyId} classes={classMarks(project)} groups={positionGroups(project, summary, run?.groups ?? null, links.company)}/>
      <p className="read-links"><a href={links.points}>{shown ? `See how the ${shown} was worked out` : "See how the range was worked out"}</a></p>
    </section>
    <div className="read-two">
      <section aria-labelledby="read-firm"><h2 id="read-firm">{alone || three ? "How firm is first place?" : "How firm is that?"}</h2>
        {bounds ? <p>{settledSentence(project, summary.bounds?.rows ?? [], companyId)}</p>
          : waiting ? <p role="status">Running it again…</p>
            : robustness.status === "error" ? <p role="alert">The re-runs did not finish. <button type="button" onClick={robustness.retry}>Try again</button></p>
            : !ran || !run ? <p>{project.smaa ? "The re-runs could not be done for this model." : "Not tested: the model does not say what is uncertain."}</p>
              : three ? <ul className="read-firm">{three.map(c => <li key={c.when}><b>{reruns(c.share)}</b><span>in 100 re-runs, {c.when}</span></li>)}</ul>
                : first ? <ul className="read-firm"><li><b>{reruns(ran.first.share)}</b><span>in 100 re-runs it comes first{hasCases(project) ? ", with company claims held fixed" : ""}</span></li></ul>
                  : <p>{placeRange(ran.rank_low, ran.rank_high, run.coverage)}</p>}
        {(bounds ?? (!waiting && (ran ?? (robustness.status === "ready" && project.smaa)))) && <p className="read-links"><a href={links.reruns}>{bounds ? "See what the unknowns could change" : "See what the re-runs change"}</a></p>}
      </section>
      {reading && <RestsOn project={project} reading={reading} evidenceUsed={summary.readings?.evidence_used ?? false} links={links}/>}
      <section aria-labelledby="read-ask"><h2 id="read-ask">What to ask first</h2>
        {reading?.ask_first.length ? <ol className="read-questions">{reading.ask_first.map(item => <li key={item.criterion_id}>{questionText(project, item)}</li>)}</ol> : <p>Nothing stands out.</p>}
      </section>
      <section aria-labelledby="read-change"><h2 id="read-change">What would change the call</h2>
        <p>{row ? changeSentence(project, row) : missingSentence(project, reading, bounds?.missing_criteria ?? [])}</p>
        {row?.fragility?.status === "change" && row.fragility.criterion_id && <p className="read-links"><a href={links.weight(companyId, row.fragility.criterion_id)}>See that change</a></p>}
      </section>
    </div>
  </>;
}
