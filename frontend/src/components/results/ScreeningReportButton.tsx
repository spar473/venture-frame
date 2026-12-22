import { useRef, useState, useLayoutEffect } from "react";
import { api } from "../../api/client";
import type { EvidenceDossier, Project } from "../../api/types";
import type { AnalysisContext } from "../../state/analysisContext";
import { RESET_DOWNLOAD, useTrialDownloadGuard } from "../WeightTrialGate";
import { saveDownload } from "./downloads";
import { LAST_DATE, NO_DOWNLOAD_TEXT, UNFINISHED_DATE, type DownloadTextState } from "./downloadText";

/** Downloads one self-contained HTML screening report written by Python. Looking never changes the
 * project; a what-if trial blocks it with the same Reset message as every other download, and a
 * Reset or a change of revision permanently invalidates an earlier in-flight request. The date and
 * the notes are the user's own words for this one file: never filled in and never stored. */
export function ScreeningReportButton({ project, context, dossier, trial, text }: {
  project: Project; context: AnalysisContext; dossier?: EvidenceDossier | null; text?: DownloadTextState; trial: { active: boolean; generation: number };
}) {
  const guard = useTrialDownloadGuard(trial);
  const localText = useState(NO_DOWNLOAD_TEXT);
  const [{ reportDate, notes }, setText] = text ?? localText;
  const dateField = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const controller = useRef<AbortController | null>(null);
  useLayoutEffect(() => () => { controller.current?.abort(); }, [context.fingerprint, context.configuration.scenario_id]);
  async function download() {
    const ticket = guard.ticket();
    if (ticket === null || trial.active) return;
    if (dateField.current?.validity.badInput) { setError(UNFINISHED_DATE); return; }
    controller.current?.abort();
    const mine = new AbortController(); controller.current = mine;
    setBusy(true); setError(null);
    const lines = notes.split(/\r?\n/).filter(line => line.trim() !== "");
    try {
      const file = await api.exportScreeningReport({ project: structuredClone(project), configuration: context.configuration, include_incomplete_bounds: true, ...(dossier ? { dossier } : {}),
        ...(reportDate ? { generated_on: reportDate } : {}), ...(lines.length ? { notes: lines } : {}) }, context.fingerprint, mine.signal);
      if (mine.signal.aborted || !guard.permits(ticket) || controller.current !== mine) return;
      saveDownload(file.blob, file.filename);
    } catch (failure: unknown) {
      if (!mine.signal.aborted && guard.permits(ticket)) setError(failure instanceof Error ? failure.message : String(failure));
    } finally { if (controller.current === mine) setBusy(false); }
  }
  return <div className="results-controls" role="group" aria-label="Screening report">
    <label className="muted small">Report date (optional) <input ref={dateField} type="date" max={LAST_DATE} value={reportDate} onChange={event => { const value = event.target.value; setText(old => ({ ...old, reportDate: value })); }}/></label>
    <label className="muted small">Notes to print (optional): up to 20 lines of 300 characters <textarea rows={2} cols={44} value={notes} onChange={event => { const value = event.target.value; setText(old => ({ ...old, notes: value })); }}/></label>
    <button type="button" disabled={trial.active || guard.disabled || busy || project.alternatives.length === 0} onClick={() => void download()}>Download screening report</button>
    {trial.active && <span className="muted small">{RESET_DOWNLOAD}</span>}
    {busy && <span role="status">Preparing the report…</span>}
    {error && <p role="alert">{error}</p>}
  </div>;
}
