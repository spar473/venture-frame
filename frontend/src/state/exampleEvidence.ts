import { useCallback } from "react";
import { api } from "../api/client";
import type { ExampleEvidence, EvidenceDossier } from "../api/types";
import { canonical } from "./analysisContext";
import { useAnalysisRequest } from "./useAnalysisRequest";

/** The dossier a bundled example ships, only for an unchanged copy of that example. */
export async function findExampleEvidence(projectId: string, fingerprint: string): Promise<ExampleEvidence | null> {
  for (const example of await api.examples()) {
    if (!example.has_evidence || example.project_id !== projectId) continue;
    const shipped = await api.exampleEvidence(example.name);
    if (shipped.project_fingerprint === fingerprint) return shipped;
  }
  return null;
}

/** The decision record a bundled example ships, in its own text, only for an unchanged copy of it. */
export async function findExampleDecision(projectId: string, fingerprint: string, signal?: AbortSignal): Promise<string | null> {
  for (const example of await api.examples()) {
    if (!example.has_decision || example.project_id !== projectId) continue;
    const shipped = await api.exampleDecision(example.name, signal);
    if (shipped.project_fingerprint === fingerprint) return shipped.record_text;
  }
  return null;
}

/** The evidence Read shows: what this session has opened, else what the example ships. Reading it
 * opens nothing in the Evidence tab and changes no project. */
export function useReadEvidence(projectId: string, fingerprint: string, opened: EvidenceDossier | null): { ready: boolean; dossier: unknown } {
  const load = useCallback(async () => (await findExampleEvidence(projectId, fingerprint))?.dossier ?? null, [projectId, fingerprint]);
  const shipped = useAnalysisRequest<unknown>(canonical({ projectId, fingerprint, kind: "read-evidence" }), opened === null, load, 0);
  if (opened) return { ready: true, dossier: opened };
  // No shipped evidence is an ordinary answer; a failed look says only that none is shown.
  return { ready: shipped.status !== "loading", dossier: shipped.status === "ready" ? shipped.result : null };
}
