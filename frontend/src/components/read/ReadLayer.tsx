import { useEffect, useLayoutEffect, useMemo, useRef } from "react";
import type { EvidenceDossier, Project } from "../../api/types";
import { PRODUCT_NAME } from "../../product";
import { BASE_SELECTION, resolveContext } from "../../state/analysisContext";
import { useReadEvidence } from "../../state/exampleEvidence";
import { hashFor, type Place } from "../../state/navigation";
import { useReadSummary } from "../../state/useReadSummary";
import { useScreeningRobustness } from "../../state/useScreeningRobustness";
import type { DecisionState } from "../DecisionRecordPanel";
import { CompanyPage } from "./CompanyPage";
import { DecisionPage } from "./DecisionPage";
import { QuestionsPage } from "./QuestionsPage";
import { partnerName } from "./readText";
import { ShortlistPage, type ReadLinks } from "./ShortlistPage";

/** The plain first layer: what should we do? It reads the project's saved method and base model
 * under one partner, whatever Workings is looking at, and it changes nothing. */
export function ReadLayer({ project, fingerprint, place, dossier, recorded, unsaved, onPlace }: {
  project: Project; fingerprint: string; place: Place; dossier: EvidenceDossier | null; recorded: DecisionState; unsaved: boolean;
  onPlace: (place: Place, options?: { replace?: boolean }) => void;
}) {
  const partner = project.weight_profiles.find(p => p.id === place.partner)?.id ?? project.weight_profiles[0]?.id;
  const context = useMemo(() => resolveContext(project, fingerprint, { ...BASE_SELECTION, profileId: partner ?? null }), [project, fingerprint, partner]);
  const evidence = useReadEvidence(project.id, fingerprint, dossier);
  const summary = useReadSummary(project, context, evidence);
  const ranked = summary.status === "ready" && summary.result.status === "available";
  const robustness = useScreeningRobustness(project, context, ranked);
  const company = place.page === "company" && project.alternatives.some(a => a.id === place.item) ? place.item : undefined;
  const page = company ? "company" : place.page === "questions" || place.page === "decision" ? place.page : "shortlist";
  const here: Place = { layer: "read", ...(page !== "shortlist" && { page }), ...(company && { item: company }) };
  const link = (at: Place) => hashFor({ page: "editor", id: project.id, at: { ...at, ...(partner && { partner }) } });
  const links: ReadLinks = {
    company: id => link({ layer: "read", page: "company", item: id }),
    questions: link({ layer: "workings", page: "questions", from: here }),
    decision: link({ layer: "workings", page: "decision", from: here }),
    points: link({ layer: "workings", page: "points", ...(company && { item: company }), from: here }),
    reruns: link({ layer: "workings", page: "reruns", ...(company && { item: company }), from: here }),
    weight: (item, rating) => link({ layer: "workings", page: "sensitivity", item, rating, from: here }),
    source: (item, rating) => link({ layer: "workings", page: "evidence", item, rating, from: here }),
  };

  // Without the re-runs the shortlist cannot say what is too close to call, so it waits for them.
  const waiting = page === "shortlist" && ranked && robustness.status === "loading";
  // A new page starts at its top, and a keyboard or screen reader starts at its heading.
  const main = useRef<HTMLElement>(null), at = `${page} ${company ?? ""}`, shown = useRef("");
  useLayoutEffect(() => { window.scrollTo(0, 0); }, [at]);
  const ready = page === "decision" ? recorded.status !== "loading" : summary.status === "ready" && !waiting;
  useEffect(() => {
    if (!ready || shown.current === at) return;
    shown.current = at; main.current?.querySelector("h1")?.focus({ preventScroll: true });
  }, [ready, at]);

  const result = summary.status === "ready" ? summary.result : null;
  const readable = result && (result.status === "available" || result.bounds?.status === "available") ? result : null;
  return <div className="reader">
    <header className="read-bar">
      <a className="read-home" href="#/">{PRODUCT_NAME}</a>
      <nav aria-label="Pages">{([["shortlist", "Shortlist"], ["questions", "Questions"], ["decision", "Decision"]] as const).map(([id, label]) =>
        <a key={id} href={link({ layer: "read", ...(id !== "shortlist" && { page: id }) })} aria-current={page === id ? "page" : undefined}>{label}</a>)}</nav>
      <span className="spacer"/>
      <a href={links.points}>Workings</a>
      <a className="read-edit" href={hashFor({ page: "editor", id: project.id, at: { layer: "edit" } })}>Edit the model</a>
    </header>
    <main ref={main}>
      {unsaved && <p className="read-unsaved">This shows changes that are not saved yet.</p>}
      {page !== "decision" && project.weight_profiles.length > 1 && <div className="read-partners" role="group" aria-label="Partner weighting">
        {project.weight_profiles.map(p => <button key={p.id} type="button" aria-pressed={p.id === partner}
          onClick={() => onPlace({ ...here, partner: p.id }, { replace: true })}>{partnerName(project, p.id)}</button>)}
      </div>}
      {page === "decision" ? <DecisionPage project={project} state={recorded} links={links}/> : <>
      {(summary.status === "loading" || waiting) && project.alternatives.length > 0 && <p role="status">Loading…</p>}
      {summary.status === "error" && <p role="alert">This page could not be worked out. <button type="button" onClick={summary.retry}>Try again</button></p>}
      {(project.alternatives.length === 0 || (result && !readable)) && <><h1 tabIndex={-1}>There is no shortlist yet.</h1><p className="read-lead">This model is not finished, so there is nothing to read.</p></>}
      {page === "shortlist" && ranked && robustness.status === "error" && <p role="alert">The re-runs did not finish, so this does not show which are too close to call. <button type="button" onClick={robustness.retry}>Try again</button></p>}
      {readable && !waiting && (page === "questions" ? <QuestionsPage project={project} summary={readable} links={links}/> : company
        ? <CompanyPage key={company} project={project} context={context} companyId={company} summary={readable} robustness={robustness} links={links}/>
        : <ShortlistPage project={project} summary={readable} robustness={robustness.status === "ready" ? robustness.result : null} links={links}/>)}
      </>}
    </main>
  </div>;
}
