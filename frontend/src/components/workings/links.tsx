import type { Project } from "../../api/types";
import { companyName } from "../read/readText";

/** Moves between Workings pages. They stay behind the same Read page, so Back still returns to it. */
export interface WorkingLinks {
  points: (companyId?: string) => void;
  reruns: (companyId?: string) => void;
  weight: (companyId: string, criterionId: string) => void;
  source: (companyId: string, criterionId: string) => void;
}

export function CompanyLink({ project, id, onOpen }: { project: Project; id: string; onOpen: () => void }) {
  return <button type="button" className="link" onClick={onOpen}>{companyName(project, id)}</button>;
}
