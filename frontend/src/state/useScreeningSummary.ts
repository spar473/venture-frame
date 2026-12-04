import { useCallback } from "react";
import { api } from "../api/client";
import type { EvidenceDossier, Project } from "../api/types";
import { analysisKey, canonical, type AnalysisContext } from "./analysisContext";
import { useAnalysisRequest } from "./useAnalysisRequest";

/** The screening summary for one revision, profile and scenario (and the dossier, when one is
 * loaded). Python computes every number; a response for another context is never shown. */
export function useScreeningSummary(project: Project, context: AnalysisContext, dossier?: EvidenceDossier | null) {
  const key = canonical({ analysis: analysisKey({ ...context, criterionId: null }, "screening-summary"), dossier: dossier ?? null });
  const load = useCallback(async (signal: AbortSignal) => {
    const result = await api.screeningSummary(project, context.configuration, signal, dossier ?? undefined);
    if (result.project_fingerprint !== context.fingerprint || canonical(result.configuration) !== canonical(context.configuration) ||
        (result.status === "available" && (result.weight_profile_id !== context.resolvedProfileId || result.scenario_id !== context.scenarioId)) ||
        (result.bounds?.status === "available" && (result.bounds.weight_profile_id !== context.resolvedProfileId || result.bounds.scenario_id !== context.scenarioId))) {
      throw new Error("Screening summary does not match the selected revision and configuration.");
    }
    return result;
  }, [project, context, dossier]);
  return useAnalysisRequest(key, project.alternatives.length > 0, load);
}
