import { useState } from "react";
import type { Issue, Project, ValidationReport } from "../api/types";
import { InfoDisclosure } from "./InfoDisclosure";
import { blockingErrorsOf, parseIssuePath, unknownsOf, warningsOf } from "../model/issues";

interface Props {
  report: ValidationReport;
  onGo: (issue: Issue) => void;
  /** Used only to name the company and criterion of an unknown rating instead of showing ids. */
  project?: Project;
}

function unknownLabel(issue: Issue, project: Project | undefined): string {
  const target = parseIssuePath(issue.path);
  if (!project || target.kind !== "performance") return issue.message;
  const alternative = project.alternatives.find((a) => a.id === target.alternativeId)?.name;
  const criterion = project.criteria.find((c) => c.id === target.criterionId)?.name;
  return alternative && criterion ? `${alternative} · ${criterion}` : issue.message;
}

export function ValidationPanel({ report, onGo, project }: Props) {
  const errors = blockingErrorsOf(report);
  const unknowns = unknownsOf(report);
  const warnings = warningsOf(report);
  // Errors always open the list; unknown ratings and warnings stay folded until asked for. An explicit toggle wins until errors change.
  const hasErrors = errors.length > 0;
  const [chosen, setChosen] = useState<{ open: boolean; hasErrors: boolean } | null>(null);
  const open = chosen?.hasErrors === hasErrors ? chosen.open : hasErrors;
  const issue = (i: Issue, k: number, kind: "error" | "unknown" | "warning") => (
    <li key={`${i.code}-${i.path}-${String(k)}`} className={kind} data-issue-code={i.code}>
      <button type="button" onClick={() => onGo(i)}>
        <span className="sev">{kind === "error" ? "Error" : kind === "unknown" ? "Unknown" : "Warning"}</span>
        <span className="msg">{kind === "unknown" ? unknownLabel(i, project) : i.message}</span>
      </button> <InfoDisclosure label="Details for this message"><code>{i.code}</code> {i.path}</InfoDisclosure>
    </li>
  );
  return (
    <aside className="validation" aria-label="Problems">
      <h2>
        Model checks{" "}
        {errors.length > 0 && <span className="badge bad" aria-label={`${String(errors.length)} errors`}>
          {errors.length}
        </span>}{" "}
        {unknowns.length > 0 && <span className="badge unknown" aria-label={`${String(unknowns.length)} unknown`} title="Ratings not yet evidenced">
          {unknowns.length} unknown
        </span>}{" "}
        {warnings.length > 0 && <span className="badge warn" aria-label={`${String(warnings.length)} warnings`}>
          {warnings.length}
        </span>}
      </h2>
      {report.issues.length === 0 ? (
        <p className="ok-text">Model complete</p>
      ) : (
        <>
          {!hasErrors && unknowns.length > 0 && <p className="muted unknown-text">
            {unknowns.length === 1 ? "One rating is" : `${String(unknowns.length)} ratings are`} unknown: evidence needed. Unknown is not zero.
          </p>}
          <button type="button" className="link issue-toggle" aria-expanded={open} onClick={() => setChosen({ open: !open, hasErrors })}>
            {open ? "Hide details" : `Show ${String(report.issues.length)} note${report.issues.length === 1 ? "" : "s"}`}
          </button>
          <ul className="issue-list" hidden={!open}>
            {errors.map((i, k) => issue(i, k, "error"))}
            {unknowns.map((i, k) => issue(i, k, "unknown"))}
            {warnings.map((i, k) => issue(i, k, "warning"))}
          </ul>
        </>
      )}
    </aside>
  );
}
