import { useEffect, useRef } from "react";
import type { EvidenceDossier, Project } from "../../api/types";
import type { AnalysisContext } from "../../state/analysisContext";
import { useReadEvidence } from "../../state/exampleEvidence";
import type { WorkingName } from "../../state/navigation";
import { useReadSummary } from "../../state/useReadSummary";
import { classMarks, companyName, outOf100 } from "../read/readText";
import type { WorkingLinks } from "./links";
import { CompanyPoints, ShortlistPoints } from "./PointsPage";
import { RerunsPage } from "./RerunsPage";

/** The exact working behind a number on a Read page, for one company or the whole shortlist. It
 * follows the partner and scenario being viewed, like every other Workings page. */
export function WorkingPage({ page, project, context, companyId, dossier, links }: {
  page: WorkingName; project: Project; context: AnalysisContext; companyId: string | undefined; dossier: EvidenceDossier | null; links: WorkingLinks;
}) {
  const summary = useReadSummary(project, context, useReadEvidence(project.id, context.fingerprint, dossier));
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => { heading.current?.focus({ preventScroll: true }); }, [page, companyId]);
  const result = summary.status === "ready" ? summary.result : null, unknown = result?.bounds?.status === "available";
  const readable = result && (result.status === "available" || unknown) ? result : null;
  const row = readable?.rows.find(r => r.alternative_id === companyId), name = companyId ? companyName(project, companyId) : "";
  const title = page === "points"
    ? !companyId ? "How the numbers were worked out" : row ? `How ${name}'s ${outOf100(row.value, classMarks(project).find(c => c.id === row.class_id))} was worked out` : `How ${name}'s points were worked out`
    : unknown ? "What the unknown ratings could change" : `What the re-runs change${companyId ? ` for ${name}` : ""}`;
  const open = page === "points" ? links.points : links.reruns;
  return <section className="panel working-page" aria-label={page === "points" ? "Points" : "Re-runs"}>
    <h2 ref={heading} tabIndex={-1}>{title}</h2>
    <label>Company <select aria-label="Company to explain" value={companyId ?? ""} onChange={event => open(event.target.value || undefined)}>
      <option value="">The whole shortlist</option>{project.alternatives.map(a => <option key={a.id} value={a.id}>{companyName(project, a.id)}</option>)}
    </select></label>
    {summary.status === "loading" && <p role="status">Loading…</p>}
    {summary.status === "error" && <><p role="alert">{summary.message}</p><button type="button" onClick={summary.retry}>Try again</button></>}
    {result && !readable && <p role="status">{result.reason || "This model is not finished, so there is nothing to work out."}</p>}
    {readable && (page === "reruns" ? <RerunsPage project={project} context={context} summary={readable} companyId={companyId} links={links}/>
      : companyId ? <CompanyPoints project={project} summary={readable} profileId={context.resolvedProfileId ?? ""} companyId={companyId} links={links}/>
        : <ShortlistPoints project={project} summary={readable} profileId={context.resolvedProfileId ?? ""} links={links}/>)}
  </section>;
}
