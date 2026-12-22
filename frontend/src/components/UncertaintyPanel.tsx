import { useState } from "react";
import type { Distribution, Issue, Operation, Project, SmaaModel } from "../api/types";
import { buildTree, flatten, isLeaf } from "../model/tree";
import { canonical, type AnalysisContext } from "../state/analysisContext";
import { useApply, useDraft } from "../state/unapplied";
import { useMethodIssues } from "../state/useMethodIssues";
import { ConfirmDialog } from "./ui";
import { IssueText } from "./IssueText";

const SMAA = "smaa2";
type Kind = Distribution["kind"];
type GroupKind = "fixed" | "unknown" | "rating_intervals" | "ranking";

interface DraftCell {
  alternative: string; criterion: string; kind: Kind;
  lower: string; mode: string; upper: string; outcomes: { outcome: string; probability: string }[]; shared: string;
}
/** order: best first, for a ranking; held: children kept at the profile's local weight. */
interface DraftGroup { parent: string | null; kind: GroupKind; intervals: Record<string, [string, string]>; order: string[]; held: string[] }
interface Draft { cells: DraftCell[]; groups: DraftGroup[] }

const smaaIssue = (i: Issue) => i.path === "smaa" || i.path.startsWith("smaa.") || i.code === "NOTHING_UNCERTAIN";
const slug = (name: string) => name.trim().replace(/[^A-Za-z0-9]+/g, "_").replace(/^_+|_+$/g, "").toLowerCase().slice(0, 48) || "shared";

/** Sibling groups that can vary: the top level and every criterion with two or more children. */
function siblingGroups(project: Project): { parent: string | null; name: string; children: string[] }[] {
  const parents = [null, ...project.criteria.filter((c) => !isLeaf(project.criteria, c.id)).map((c) => c.id)];
  return parents.map((parent) => ({
    parent,
    name: parent === null ? "Top level" : project.criteria.find((c) => c.id === parent)?.name ?? parent,
    children: project.criteria.filter((c) => (c.parent_id ?? null) === parent).sort((a, b) => a.order - b.order).map((c) => c.id),
  })).filter((g) => g.children.length > 1);
}

function draftOf(model: SmaaModel | null | undefined, project: Project): Draft {
  const sharedOf = new Map<string, string>();
  for (const s of model?.shared_draws ?? []) for (const c of s.cells) sharedOf.set(`${c.alternative_id}:${c.criterion_id}`, s.id);
  const cells = (model?.cells ?? []).map((c): DraftCell => {
    const d = c.distribution;
    const base = { alternative: c.alternative_id, criterion: c.criterion_id, kind: d.kind, lower: "", mode: "", upper: "", outcomes: [],
      shared: sharedOf.get(`${c.alternative_id}:${c.criterion_id}`) ?? "" };
    if (d.kind === "uniform") return { ...base, lower: String(d.lower), upper: String(d.upper) };
    if (d.kind === "triangular") return { ...base, lower: String(d.lower), mode: String(d.mode), upper: String(d.upper) };
    if (d.kind === "discrete") return { ...base, outcomes: d.values.map((v, i) => ({ outcome: String(v), probability: String(d.probabilities[i]) })) };
    return { ...base, outcomes: d.labels.map((v, i) => ({ outcome: v, probability: String(d.probabilities[i]) })) };
  });
  const groups = siblingGroups(project).map(({ parent, children }): DraftGroup => {
    const given = model?.groups.find((g) => g.parent_id === parent);
    const held = given?.held ?? [];
    return { parent, kind: given?.kind ?? "fixed", held,
      order: given?.order?.length ? given.order : children.filter((c) => !held.includes(c)),
      intervals: Object.fromEntries(children.map((c) => {
        const pair = given?.intervals[c];
        return [c, pair ? [String(pair[0]), String(pair[1])] : ["", ""]];
      })) };
  });
  return { cells, groups };
}

/** The draft as an uncertainty section, or the first entry that cannot be read. Rules are the engine's. */
function modelOf(draft: Draft, cellName: (c: DraftCell) => string, criterionName: (id: string) => string): SmaaModel | string {
  const num = (text: string, what: string) => { const v = Number(text.trim()); if (text.trim() === "" || !Number.isFinite(v)) throw Error(`${what} must be a number.`); return v; };
  try {
    const cells = draft.cells.map((c) => {
      const where = cellName(c);
      let distribution: Distribution;
      if (c.kind === "uniform") distribution = { kind: "uniform", lower: num(c.lower, `The lower bound for ${where}`), upper: num(c.upper, `The upper bound for ${where}`) };
      else if (c.kind === "triangular") distribution = { kind: "triangular", lower: num(c.lower, `The lower bound for ${where}`), mode: num(c.mode, `The mode for ${where}`), upper: num(c.upper, `The upper bound for ${where}`) };
      else {
        if (c.outcomes.length === 0) throw Error(`Add an outcome for ${where}.`);
        const pairs = c.outcomes.map(({ outcome, probability }) => {
          if (!outcome.trim()) throw Error(`An outcome for ${where} must not be empty.`);
          return [outcome.trim(), num(probability, `A probability for ${where}`)] as const;
        });
        distribution = c.kind === "discrete"
          ? { kind: "discrete", values: pairs.map(([v]) => num(v, `An outcome for ${where}`)), probabilities: pairs.map(([, p]) => p) }
          : { kind: "categorical", labels: pairs.map(([v]) => v), probabilities: pairs.map(([, p]) => p) };
      }
      return { alternative_id: c.alternative, criterion_id: c.criterion, distribution };
    });
    const groups = draft.groups.filter((g) => g.kind !== "fixed").map((g) => ({
      parent_id: g.parent, kind: g.kind as "unknown" | "rating_intervals" | "ranking",
      intervals: g.kind !== "rating_intervals" ? {} : Object.fromEntries(Object.entries(g.intervals).filter(([child]) => !g.held.includes(child)).map(([child, [lo, hi]]) =>
        [child, [num(lo, `The lower rating for ${criterionName(child)}`), num(hi, `The upper rating for ${criterionName(child)}`)] as [number, number]])),
      ...(g.kind === "ranking" ? { order: g.order.filter((c) => !g.held.includes(c)) } : {}),
      ...(g.held.length ? { held: g.held } : {}),
    }));
    const shared = new Map<string, { alternative_id: string; criterion_id: string }[]>();
    for (const c of draft.cells) if (c.shared.trim()) {
      const id = slug(c.shared); shared.set(id, [...(shared.get(id) ?? []), { alternative_id: c.alternative, criterion_id: c.criterion }]);
    }
    return { dependence: "independent", cells, groups, shared_draws: [...shared].map(([id, refs]) => ({ id, cells: refs })) };
  } catch (error: unknown) {
    return error instanceof Error ? error.message : String(error);
  }
}

/** State uncertainty for SMAA-2 as a draft and apply it as one undoable change. */
export function UncertaintyPanel({ project, context, busy, apply, onUnapplied }: {
  project: Project; context: AnalysisContext; busy: boolean; apply: (ops: Operation[]) => Promise<boolean>;
  onUnapplied?: (unapplied: boolean) => void;
}) {
  const saved = project.smaa ?? null;
  return <UncertaintyEditor project={project} context={context} busy={busy} apply={apply} onUnapplied={onUnapplied} saved={saved}/>;
}

function UncertaintyEditor({ project, context, busy, apply, onUnapplied, saved }: {
  project: Project; context: AnalysisContext; busy: boolean; apply: (ops: Operation[]) => Promise<boolean>;
  onUnapplied: ((unapplied: boolean) => void) | undefined; saved: SmaaModel | null;
}) {
  const leaves = flatten(buildTree(project.criteria)).map((e) => e.node).filter((n) => isLeaf(project.criteria, n.id));
  const alternatives = project.alternatives.map((a) => a.id);
  const { draft, setDraft, restart, edited } = useDraft({ saved, basis: project, fresh: (p) => draftOf(saved, p),
    structure: [siblingGroups(project).map((g) => [g.parent, g.children]), leaves.map((l) => l.id), alternatives],
    // A cell stays while its alternative and criterion exist, a group while it has the same children.
    carry: (d, next) => ({
      cells: d.cells.filter((c) => alternatives.includes(c.alternative) && leaves.some((l) => l.id === c.criterion)),
      groups: next.groups.map((group) => d.groups.find((g) => g.parent === group.parent &&
        canonical(Object.keys(g.intervals)) === canonical(Object.keys(group.intervals))) ?? group),
    }) });
  const [chosen, setAdding] = useState({ alternative: "", criterion: "" });
  const adding = { ...chosen, alternative: alternatives.includes(chosen.alternative) ? chosen.alternative : alternatives[0] ?? "" };
  const [confirmRemove, setConfirmRemove] = useState(false);
  const issues = useMethodIssues(project, context, SMAA, smaaIssue);
  const criterionName = (id: string) => project.criteria.find((c) => c.id === id)?.name ?? id;
  const alternativeName = (id: string) => project.alternatives.find((a) => a.id === id)?.name ?? id;
  const labelled = (id: string) => { const s = project.criteria.find((c) => c.id === id)?.scale; return s?.type === "categorical" || s?.type === "ordinal"; };
  const cellName = (c: DraftCell) => `${alternativeName(c.alternative)} on ${criterionName(c.criterion)}`;
  const model = modelOf(draft, cellName, criterionName);
  const empty = draftOf(null, project);
  const changed = typeof model === "string" || canonical(model) !== canonical(saved ?? modelOf(empty, cellName, criterionName));
  const { applying, applyDraft } = useApply(changed && edited, apply, onUnapplied);
  const set = (patch: (d: Draft) => void) => setDraft((d) => { const next = structuredClone(d); patch(next); return next; });
  const criterion = leaves.some((l) => l.id === adding.criterion) ? adding.criterion : leaves[0]?.id ?? "";
  const taken = draft.cells.some((c) => c.alternative === adding.alternative && c.criterion === criterion);

  return <section className="panel uncertainty-editor" aria-label="Uncertainty" inert={applying}>
    <h2>Uncertainty</h2>
    <p className="muted">Stated uncertainty for SMAA-2. A distribution replaces a measurement only in SMAA-2 runs; MAVT and sorting keep
      the entered value. A missing measurement stays missing: enter it first. Supports must lie inside the value-function domain and are
      never clamped. Inputs are independent, except cells given the same shared-draw name, which move together.</p>
    {context.configuration.method !== SMAA && <p role="status">Choose the method “SMAA-2 (sampled acceptability)” in the header to see
      acceptabilities in Results.</p>}

    <h3>Measurements</h3>
    <div className="table-scroll" tabIndex={0}><table className="grid" aria-label="Uncertain measurements">
      <thead><tr><th>Measurement</th><th>Distribution</th><th>Parameters</th><th>Shared draw</th><th/></tr></thead>
      <tbody>{draft.cells.map((c, i) => {
        const name = cellName(c);
        const field = (key: "lower" | "mode" | "upper", label: string) =>
          <label key={key}>{label} <input aria-label={`${label} for ${name}`} value={c[key]}
            onChange={(e) => set((d) => { const row = d.cells[i]; if (row) row[key] = e.target.value; })}/></label>;
        return <tr key={`${c.alternative}:${c.criterion}`}>
          <th scope="row">{name}</th>
          <td><select aria-label={`Distribution for ${name}`} value={c.kind}
            onChange={(e) => set((d) => { const row = d.cells[i]; if (row) row.kind = e.target.value as Kind; })}>
            {labelled(c.criterion) ? <option value="categorical">Categorical</option> : <>
              <option value="uniform">Uniform</option><option value="triangular">Triangular</option><option value="discrete">Discrete</option></>}
          </select></td>
          <td>{c.kind === "uniform" ? <>{field("lower", "Lower")}{field("upper", "Upper")}</>
            : c.kind === "triangular" ? <>{field("lower", "Lower")}{field("mode", "Mode")}{field("upper", "Upper")}</>
              : <><table className="grid compact" aria-label={`Outcomes for ${name}`}><thead><tr><th>Outcome</th><th>Probability</th><th/></tr></thead><tbody>
                {c.outcomes.map((pair, index) => <tr key={index}><td><input aria-label={`Outcome ${index + 1} for ${name}`} value={pair.outcome} onChange={e => set(d => { const p = d.cells[i]?.outcomes[index]; if (p) p.outcome = e.target.value; })}/></td>
                  <td><input aria-label={`Probability ${index + 1} for ${name}`} value={pair.probability} onChange={e => set(d => { const p = d.cells[i]?.outcomes[index]; if (p) p.probability = e.target.value; })}/></td>
                  <td><button type="button" aria-label={`Remove outcome ${index + 1} for ${name}`} onClick={() => set(d => { d.cells[i]?.outcomes.splice(index, 1); })}>Remove</button></td></tr>)}
              </tbody></table><button type="button" onClick={() => set(d => { d.cells[i]?.outcomes.push({ outcome: "", probability: "" }); })}>Add outcome for {name}</button></>}</td>
          <td><input aria-label={`Shared draw for ${name}`} value={c.shared}
            onChange={(e) => set((d) => { const row = d.cells[i]; if (row) row.shared = e.target.value; })}/></td>
          <td><button type="button" aria-label={`Remove distribution for ${name}`} onClick={() => set((d) => { d.cells.splice(i, 1); })}>Remove</button></td>
        </tr>;
      })}</tbody>
    </table></div>
    {draft.cells.length === 0 && <p>No measurement has a stated distribution.</p>}
    <p className="class-row">
      <label>Alternative <select aria-label="New uncertain alternative" value={adding.alternative}
        onChange={(e) => setAdding((a) => ({ ...a, alternative: e.target.value }))}>
        {project.alternatives.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}</select></label>
      <label>Criterion <select aria-label="New uncertain criterion" value={criterion}
        onChange={(e) => setAdding((a) => ({ ...a, criterion: e.target.value }))}>
        {leaves.map((n) => <option key={n.id} value={n.id}>{n.name}</option>)}</select></label>
      <button type="button" disabled={!adding.alternative || !criterion || taken} onClick={() => set((d) => {
        d.cells.push({ alternative: adding.alternative, criterion, kind: labelled(criterion) ? "categorical" : "uniform",
          lower: "", mode: "", upper: "", outcomes: [], shared: "" });
      })}>Add distribution</button>
    </p>

    <h3>Weights</h3>
    <p className="muted small">Fixed keeps the profile’s ratings. Unknown draws local weights uniformly within the group. Rating intervals draw
      each raw swing rating uniformly between its bounds, then normalise within the group. Ranking draws every split that keeps the
      stated order, best first. A held child keeps the profile’s weight in every draw (use it for a child the profile rates 0, such as a
      screened-only mandate); the others share the rest. Judgement can propose these for you.</p>
    {draft.groups.map((g, i) => {
      const name = siblingGroups(project).find((group) => group.parent === g.parent)?.name ?? "group";
      return <fieldset key={String(g.parent)} aria-label={`Weights under ${name}`}>
        <legend>{name}</legend>
        <select aria-label={`Weight uncertainty under ${name}`} value={g.kind}
          onChange={(e) => set((d) => { const row = d.groups[i]; if (row) row.kind = e.target.value as GroupKind; })}>
          <option value="fixed">Fixed</option><option value="unknown">Unknown</option><option value="rating_intervals">Rating intervals</option>
          <option value="ranking">Ranking</option>
        </select>
        {g.kind !== "fixed" && <span className="class-row">{Object.keys(g.intervals).map((child) => <label key={child}>
          <input type="checkbox" aria-label={`Hold ${criterionName(child)} at the profile’s weight`} checked={g.held.includes(child)}
            onChange={(e) => set((d) => { const row = d.groups[i]; if (!row) return;
              row.held = e.target.checked ? [...row.held, child] : row.held.filter((c) => c !== child);
              row.order = e.target.checked ? row.order.filter((c) => c !== child) : row.order.includes(child) ? row.order : [...row.order, child]; })}/>
          {" "}Hold {criterionName(child)}</label>)}</span>}
        {g.kind === "ranking" && <ol aria-label={`Order under ${name}`}>{g.order.map((child, k) => <li key={child}>{criterionName(child)}{" "}
          <button type="button" aria-label={`Move ${criterionName(child)} up under ${name}`} disabled={k === 0}
            onClick={() => set((d) => { const row = d.groups[i]; if (!row) return; const [c] = row.order.splice(k, 1); if (c !== undefined) row.order.splice(k - 1, 0, c); })}>↑</button>
          <button type="button" aria-label={`Move ${criterionName(child)} down under ${name}`} disabled={k === g.order.length - 1}
            onClick={() => set((d) => { const row = d.groups[i]; if (!row) return; const [c] = row.order.splice(k, 1); if (c !== undefined) row.order.splice(k + 1, 0, c); })}>↓</button>
        </li>)}</ol>}
        {g.kind === "rating_intervals" && Object.entries(g.intervals).filter(([child]) => !g.held.includes(child)).map(([child, [lo, hi]]) => <span key={child} className="class-row">
          {criterionName(child)}
          <input aria-label={`Lower rating for ${criterionName(child)}`} value={lo}
            onChange={(e) => set((d) => { const row = d.groups[i]; if (row) row.intervals[child] = [e.target.value, row.intervals[child]?.[1] ?? ""]; })}/>
          to <input aria-label={`Upper rating for ${criterionName(child)}`} value={hi}
            onChange={(e) => set((d) => { const row = d.groups[i]; if (row) row.intervals[child] = [row.intervals[child]?.[0] ?? "", e.target.value]; })}/>
        </span>)}
      </fieldset>;
    })}

    {typeof model === "string" && <p role="alert">{model}</p>}
    <p>
      <button type="button" className="primary" disabled={busy || !changed || typeof model === "string"}
        onClick={() => { if (typeof model !== "string") void applyDraft([{ op: "set_smaa_model", smaa: model }]); }}>Apply uncertainty</button>{" "}
      <button type="button" disabled={!changed} onClick={restart}>Cancel changes</button>{" "}
      <button type="button" disabled={busy || saved === null} onClick={() => setConfirmRemove(true)}>Remove all uncertainty</button>
    </p>
    <h3>Checks on the saved uncertainty</h3>
    {issues.status === "loading" && <p role="status">Checking uncertainty…</p>}
    {issues.status === "error" && <><p role="alert">{issues.message}</p><button type="button" onClick={issues.retry}>Retry check</button></>}
    {issues.status === "ready" && (issues.result.length === 0
      ? <p role="status">No problems with the saved uncertainty.</p>
      : <ul className="issue-list inline" aria-label="Uncertainty issues">{issues.result.map((issue, i) =>
        <li key={i} className={issue.severity}><IssueText code={issue.code} message={issue.message} path={issue.path}/></li>)}</ul>)}
    {confirmRemove && <ConfirmDialog title="Remove all uncertainty" danger
      message="The uncertainty section is removed from the project, which is then saved at the lowest schema version it needs. You can undo this."
      confirmLabel="Remove uncertainty" onCancel={() => setConfirmRemove(false)}
      onConfirm={() => { setConfirmRemove(false); void apply([{ op: "clear_smaa_model" }]); }}/>}
  </section>;
}
