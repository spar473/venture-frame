import { useLayoutEffect, useRef, useState } from "react";
import { api } from "../../api/client";
import type { EvidenceDossier, Project } from "../../api/types";
import { MEMO_WORDING } from "../../product";
import type { AnalysisContext } from "../../state/analysisContext";
import { RESET_DOWNLOAD, useTrialDownloadGuard } from "../WeightTrialGate";
import { saveDownload } from "./downloads";
import { LAST_DATE, NO_DOWNLOAD_TEXT, UNFINISHED_DATE, type DownloadTextState } from "./downloadText";

/** Downloads one company's screening memo, written by Python from the saved model. A decision
 * record file is optional: Python verifies it and only then shows its recommendation; without one
 * the memo says no decision is recorded. Looking never changes the project, and a what-if trial
 * blocks the download like every other download. */
export function MemoButton({ project, context, dossier, trial, text: kept }: {
  project: Project; context: AnalysisContext; dossier?: EvidenceDossier | null; text?: DownloadTextState; trial: { active: boolean; generation: number };
}) {
  const guard = useTrialDownloadGuard(trial);
  const [chosen, setChosen] = useState("");
  const localText = useState(NO_DOWNLOAD_TEXT);
  const [{ memoDate }, setText] = kept ?? localText;
  const dateField = useRef<HTMLInputElement>(null);
  const [record, setRecord] = useState<{ name: string; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const controller = useRef<AbortController | null>(null);
  useLayoutEffect(() => () => { controller.current?.abort(); }, [context.fingerprint, context.configuration.scenario_id]);
  const alternative = project.alternatives.some(a => a.id === chosen) ? chosen : project.alternatives[0]?.id ?? "";

  async function readRecord(file: File | undefined) {
    setError(null);
    if (!file) { setRecord(null); return; }
    // Sent as the file's own text: parsing here would turn -0.0 into 0 and break the record's seal.
    const text = await file.text();
    try { JSON.parse(text); setRecord({ name: file.name, text }); }
    catch { setRecord(null); setError(`${file.name} is not a JSON decision record.`); }
  }

  async function download() {
    const ticket = guard.ticket();
    if (ticket === null || trial.active || !alternative) return;
    if (dateField.current?.validity.badInput) { setError(UNFINISHED_DATE); return; }
    controller.current?.abort();
    const mine = new AbortController(); controller.current = mine;
    setBusy(true); setError(null);
    try {
      const file = await api.exportAlternativeBrief({
        project: structuredClone(project), configuration: context.configuration, alternative_id: alternative,
        wording: { ...MEMO_WORDING, not_assessed: [...MEMO_WORDING.not_assessed] },
        ...(dossier ? { dossier } : {}), ...(record ? { decision_text: record.text } : {}), ...(memoDate ? { generated_on: memoDate } : {}),
      }, context.fingerprint, mine.signal);
      if (mine.signal.aborted || !guard.permits(ticket) || controller.current !== mine) return;
      saveDownload(file.blob, file.filename);
    } catch (failure: unknown) {
      if (!mine.signal.aborted && guard.permits(ticket)) setError(failure instanceof Error ? failure.message : String(failure));
    } finally { if (controller.current === mine) setBusy(false); }
  }

  return <div className="results-controls" role="group" aria-label="Screening memo">
    <label>Memo for <select value={alternative} onChange={event => setChosen(event.target.value)} disabled={project.alternatives.length === 0}>
      {project.alternatives.map(a => <option key={a.id} value={a.id}>{a.name}</option>)}
    </select></label>
    <label className="muted small">Decision record (optional) <input type="file" accept="application/json,.json" onChange={event => void readRecord(event.target.files?.[0])}/></label>
    <label className="muted small">Memo date (optional) <input ref={dateField} type="date" max={LAST_DATE} value={memoDate} onChange={event => { const value = event.target.value; setText(old => ({ ...old, memoDate: value })); }}/></label>
    <button type="button" disabled={trial.active || guard.disabled || busy || !alternative} onClick={() => void download()}>Download screening memo</button>
    {record && <span className="muted small">Uses {record.name}; it is verified before it is shown.</span>}
    {trial.active && <span className="muted small">{RESET_DOWNLOAD}</span>}
    {busy && <span role="status">Preparing the memo…</span>}
    {error && <p role="alert">{error}</p>}
  </div>;
}
