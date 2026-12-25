import { useCallback } from "react";
import { api } from "../api/client";
import type { Project } from "../api/types";
import { CASE_READINGS } from "../productRead";
import { analysisKey, canonical, type AnalysisContext } from "./analysisContext";
import { useAnalysisRequest } from "./useAnalysisRequest";

/** The screening summary with its readings: evidence tags, unknowns and what to ask first. */
export function useReadSummary(project: Project, context: AnalysisContext, evidence: { ready: boolean; dossier: unknown }) {
  const { ready, dossier } = evidence;
  const key = canonical({ analysis: analysisKey(context, "read-summary"), dossier });
  const load = useCallback(async (signal: AbortSignal) => {
    const result = await api.screeningSummary(project, context.configuration, signal, dossier ?? undefined, true);
    if (result.project_fingerprint !== context.fingerprint || canonical(result.configuration) !== canonical(context.configuration))
      throw new Error("The summary does not match this project and partner.");
    return result;
  }, [project, context, dossier]);
  return useAnalysisRequest(key, ready && project.alternatives.length > 0, load);
}

export interface CaseReading { when: string; share: number }

/** How often one company comes first in each configured reading of the same case. Every reading is
 * an ordinary re-run of a bundled example. Null when this is not an unchanged copy of the case. */
export function useCaseReadings(project: Project, context: AnalysisContext, companyId: string, enabled: boolean) {
  const readings = CASE_READINGS[project.id];
  const key = canonical({ analysis: analysisKey(context, "case-readings"), companyId });
  const load = useCallback(async (signal: AbortSignal): Promise<CaseReading[] | null> => {
    const [base] = readings ?? [];
    if (!readings || !base || (await api.exampleProject(base.example, signal)).project_fingerprint !== context.fingerprint) return null;
    return Promise.all(readings.map(async ({ example, when }) => {
      const { project: reading } = await api.exampleProject(example, signal);
      const run = await api.screeningRobustness(reading, context.configuration, signal);
      const row = run.rows.find(r => r.alternative_id === companyId);
      if (!run.available || !row) throw new Error("A reading of this case could not be run.");
      return { when, share: row.first.share };
    }));
  }, [readings, context, companyId]);
  return useAnalysisRequest(key, enabled && readings !== undefined, load);
}
