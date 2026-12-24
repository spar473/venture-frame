import { useIsAnalystView } from "../../state/editorViewContext";
import { displayNumber } from "./numberDisplay";

/** An engine number as text: four decimals in both views, so differently ranked companies do
 * not look tied; the Analyst view adds the full value in `title`. Formatting only. */
export function ValueText({ value }: { value: number }) {
  return useIsAnalystView() ? <span className="value-text" title={String(value)}>{displayNumber(value)}</span> : <>{displayNumber(value)}</>;
}
