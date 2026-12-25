import { useEffect, useRef } from "react";
import type { EvidenceDossier, Project } from "../../api/types";
import type { AnalysisContext } from "../../state/analysisContext";
import { useReadEvidence } from "../../state/exampleEvidence";
import { useReadSummary } from "../../state/useReadSummary";
import { changeSentence, companyName, ratingName, tenths } from "../read/readText";
import { displayNumber } from "../results/numberDisplay";

/** Above Sensitivity, when a Read page sent the reader there: the change it named, in both units,
 * with the panel below set to the weight where it happens. */
export function ChangeNote({ project, context, dossier, companyId, criterionId, onProbe }: {
  project: Project; context: AnalysisContext; dossier: EvidenceDossier | null; companyId: string; criterionId: string;
  onProbe: (weight: number) => void;
}) {
  const summary = useReadSummary(project, context, useReadEvidence(project.id, context.fingerprint, dossier));
  const row = summary.status === "ready" ? summary.result.rows.find(r => r.alternative_id === companyId) : undefined, f = row?.fragility;
  const named = f?.status === "change" && f.criterion_id === criterionId ? f : null, weight = named?.local_weight ?? null;
  const probed = useRef(false);
  useEffect(() => { if (weight !== null && !probed.current) { probed.current = true; onProbe(weight); } }, [weight, onProbe]);
  if (!row || !named || weight === null) return null;
  return <p className="note" aria-label="The change you came to see"><strong>{companyName(project, companyId)}.</strong> {changeSentence(project, row)} Exactly:
    “{ratingName(project, criterionId)}” goes from {displayNumber(named.base_local_weight ?? 0)} to {displayNumber(weight)} of its own group,
    a change of {tenths(named.weight_change ?? 0)} of the 100 points. The other weights keep their proportions.</p>;
}
