import { useEffect, useLayoutEffect, useMemo, useRef } from "react";
import type { EvidenceDossier, Project } from "../../api/types";
import { PRODUCT_NAME } from "../../product";
import { BASE_SELECTION, resolveContext } from "../../state/analysisContext";
import { useReadEvidence } from "../../state/exampleEvidence";
import { hashFor, type Place } from "../../state/navigation";
import { useReadSummary } from "../../state/useReadSummary";
import { useScreeningRobustness } from "../../state/useScreeningRobustness";
import { CompanyPage } from "./CompanyPage";
import { partnerName } from "./readText";
import { ShortlistPage, type ReadLinks } from "./ShortlistPage";

/** The plain first layer: what should we do? It reads the project's saved method and base model
 * under one partner, whatever Workings is looking at, and it changes nothing. */
export function ReadLayer({ project, fingerprint, place, dossier, unsaved, onPlace }: {
  project: Project; fingerprint: string; place: Place; dossier: EvidenceDossier | null; unsaved: boolean;
  onPlace: (place: Place, options?: { replace?: boolean }) => void;
}) {
  const partner = project.weight_profiles.find(p => p.id === place.partner)?.id ?? project.weight_profiles[0]?.id;
  const context = useMemo(() => resolveContext(project, fingerprint, { ...BASE_SELECTION, profileId: partner ?? null }), [project, fingerprint, partner]);
  const evidence = useReadEvidence(project.id, fingerprint, dossier);
  const summary = useReadSummary(project, context, evidence);
  const ranked = summary.status === "ready" && summary.result.status === "available";
  const robustness = useScreeningRobustness(project, context, ranked);
  const company = place.page === "company" && project.alternatives.some(a => a.id === place.item) ? place.item : undefined;
  const here: Place = { layer: "read", ...(company && { page: "company", item: company }) };
  const link = (at: Place) => hashFor({ page: "editor", id: project.id, at: { ...at, ...(partner && { partner }) } });
  const links: ReadLinks = {
    company: id => link({ layer: "read", page: "company", item: id }),
    points: link({ layer: "workings", page: "points", ...(company && { item: company }), from: here }),
    reruns: link({ layer: "workings", page: "reruns", ...(company && { item: company }), from: here }),
    weight: (item, rating) => link({ layer: "workings", page: "sensitivity", item, rating, from: here }),
    source: (item, rating) => link({ layer: "workings", page: "evidence", item, rating, from: here }),
  };

  // A new page starts at its top, and a keyboard or screen reader starts at its heading.
  const main = useRef<HTMLElement>(null), shown = useRef(company);
  useLayoutEffect(() => { window.scrollTo(0, 0); }, [company]);
  const ready = summary.status === "ready";
  useEffect(() => {
    if (!ready || shown.current === company) return;
    shown.current = company; main.current?.querySelector("h1")?.focus({ preventScroll: true });
  }, [ready, company]);

  const result = summary.status === "ready" ? summary.result : null;
  const readable = result && (result.status === "available" || result.bounds?.status === "available") ? result : null;
  return <div className="reader">
    <header className="read-bar">
      <a className="read-home" href="#/">{PRODUCT_NAME}</a>
      <nav aria-label="Pages"><a href={link({ layer: "read" })} aria-current={company ? undefined : "page"}>Shortlist</a></nav>
      <span className="spacer"/>
      <a href={links.points}>Workings</a>
      <a className="read-edit" href={hashFor({ page: "editor", id: project.id, at: { layer: "edit" } })}>Edit the model</a>
    </header>
    <main ref={main}>
      {unsaved && <p className="read-unsaved">This shows changes that are not saved yet.</p>}
      {project.weight_profiles.length > 1 && <div className="read-partners" role="group" aria-label="Partner weighting">
        {project.weight_profiles.map(p => <button key={p.id} type="button" aria-pressed={p.id === partner}
          onClick={() => onPlace({ ...here, partner: p.id }, { replace: true })}>{partnerName(project, p.id)}</button>)}
      </div>}
      {summary.status === "loading" && project.alternatives.length > 0 && <p role="status">Loading…</p>}
      {summary.status === "error" && <p role="alert">This page could not be worked out. <button type="button" onClick={summary.retry}>Try again</button></p>}
      {(project.alternatives.length === 0 || (result && !readable)) && <><h1 tabIndex={-1}>There is no shortlist yet.</h1><p className="read-lead">This model is not finished, so there is nothing to read.</p></>}
      {readable && (company
        ? <CompanyPage key={company} project={project} context={context} companyId={company} summary={readable} robustness={robustness} links={links}/>
        : <ShortlistPage project={project} summary={readable} robustness={robustness.status === "ready" ? robustness.result : null} links={links}/>)}
    </main>
  </div>;
}
