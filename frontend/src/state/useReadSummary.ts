import { useCallback } from "react";
import { api } from "../api/client";
import type { Project, ScreeningRobustness } from "../api/types";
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

/** The configured readings of a case, for an unchanged copy of it; null for any other project. */
async function caseProjects(project: Project, fingerprint: string, signal: AbortSignal) {
  const readings = CASE_READINGS[project.id], [base] = readings ?? [];
  if (!readings || !base || (await api.exampleProject(base.example, signal)).project_fingerprint !== fingerprint) return null;
  return Promise.all(readings.map(async reading => ({ ...reading, project: (await api.exampleProject(reading.example, signal)).project })));
}

export interface CompanyReruns { name: string; moves: string; runs: { profileId: string; run: ScreeningRobustness }[] }

/** Every reading of the case, or the project alone, run again under each partner. */
export function useCompanyReruns(project: Project, context: AnalysisContext, enabled: boolean) {
  const load = useCallback(async (signal: AbortSignal): Promise<CompanyReruns[]> => {
    const readings = await caseProjects(project, context.fingerprint, signal) ?? [{ name: "", moves: "", project }];
    return Promise.all(readings.map(async ({ name, moves, project: reading }) => ({ name, moves,
      runs: await Promise.all(project.weight_profiles.map(async ({ id }) => ({ profileId: id,
        run: await api.screeningRobustness(reading, { ...context.configuration, weight_profile_id: id }, signal) }))) })));
  }, [project, context]);
  return useAnalysisRequest(analysisKey({ ...context, criterionId: null }, "company-reruns"), enabled, load);
}

export interface CaseReading { when: string; share: number }

/** How often one company comes first in each configured reading of the same case. Every reading is
 * an ordinary re-run of a bundled example. Null when this is not an unchanged copy of the case. */
export function useCaseReadings(project: Project, context: AnalysisContext, companyId: string, enabled: boolean) {
  const key = canonical({ analysis: analysisKey(context, "case-readings"), companyId });
  const load = useCallback(async (signal: AbortSignal): Promise<CaseReading[] | null> => {
    const readings = await caseProjects(project, context.fingerprint, signal);
    return readings && Promise.all(readings.map(async ({ when, project: reading }) => {
      const run = await api.screeningRobustness(reading, context.configuration, signal);
      const row = run.rows.find(r => r.alternative_id === companyId);
      if (!run.available || !row) throw new Error("A reading of this case could not be run.");
      return { when, share: row.first.share };
    }));
  }, [project, context, companyId]);
  return useAnalysisRequest(key, enabled && project.id in CASE_READINGS, load);
}
