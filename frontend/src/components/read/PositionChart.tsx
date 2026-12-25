import { useId } from "react";
import type { ClassMark } from "./readText";

export interface PositionRow {
  id: string;
  name: string;
  href: string;
  /** Python's value and the text that shows it, or the attainable range when ratings are unknown. */
  at: { value: number } | { lower: number; upper: number };
  shown: string;
  /** Why it misses a must-have: a hollow dot with this reason. */
  missed?: string | null;
  note?: string | null;
  /** Its class. The name on the axis describes the row to a reader who cannot see the line. */
  classId?: string | null;
}
/** Rows in the engine's order. A linked group is one block: its members are too close to call. */
export interface PositionGroup { rows: PositionRow[]; close: boolean }

const percent = (value: number): string => `${String(value * 100)}%`;

/** One line per company from 0 to 100, with the stated class boundaries. It draws; it never sorts. */
export function PositionChart({ groups, classes, marked, label }: {
  groups: PositionGroup[]; classes: ClassMark[]; marked?: string; label: string;
}) {
  const axis = useId(), boundaries = classes.flatMap(c => c.lower === null ? [] : [c.lower]);
  return <div className="position-chart" role="group" aria-label={label}>
    <div className="position-axis" aria-hidden={classes.length === 0}>
      <span className="position-track">
        {classes.length > 0 ? classes.map(c => <span key={c.id} id={`${axis}-${c.id}`} className="position-class" style={{ left: percent(((c.lower ?? 0) + (c.upper ?? 1)) / 2) }}>{c.name}</span>)
          : <><span className="position-class start">0</span><span className="position-class end">100</span></>}
      </span>
    </div>
    <ol>{groups.map(group => <li key={group.rows[0]?.id} className={group.close ? "position-close" : undefined}>
      {group.close && <p className="position-note">Too close to call</p>}
      <ol>{group.rows.map(row => { const why = [row.missed, row.note].filter(Boolean).join(", "); return <li key={row.id}>
        <a href={row.href} {...(row.classId && { "aria-describedby": `${axis}-${row.classId}` })} className={`position-row${row.id === marked ? " marked" : ""}`} aria-current={row.id === marked ? "true" : undefined}>
          <span className="position-name">{row.name}{why && <small>{why}</small>}</span>
          <span className="position-track">
            <svg aria-hidden="true" preserveAspectRatio="none">
              <line className="position-line" x1="0" x2="100%" y1="50%" y2="50%"/>
              {boundaries.map(b => <line key={b} className="position-boundary" x1={percent(b)} x2={percent(b)} y1="0" y2="100%"/>)}
              {"value" in row.at ? <circle className={row.missed ? "position-dot hollow" : "position-dot"} cx={percent(row.at.value)} cy="50%" r="7"/>
                : <line className="position-range" x1={percent(row.at.lower)} x2={percent(row.at.upper)} y1="50%" y2="50%"/>}
            </svg>
          </span>
          <span className="position-number">{row.shown}</span>
        </a>
      </li>; })}</ol>
    </li>)}</ol>
  </div>;
}
