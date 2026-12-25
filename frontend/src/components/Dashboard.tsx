import { useCallback, useEffect, useRef, useState } from "react";
import { api, ApiError } from "../api/client";
import type {
  ExampleInfo,
  ProjectCopyReceipt,
  ProjectList,
  ProjectSummary,
  StarterTemplate,
  TemplateInfo,
} from "../api/types";
import { EXAMPLES_WINDOW_STARTERS, HISTORICAL_EXAMPLES, PRODUCT_TAGLINE, READ_FIRST_EXAMPLES, START_PAGE_EXAMPLES, START_PAGE_STARTERS, VENTURE_CASES } from "../product";
import { READING_EXAMPLES } from "../productRead";
import { chooseEditorView } from "../state/viewMode";
import { saveDownload } from "./results/downloads";
import { Banner, ConfirmDialog, Field, formatDateTime, Modal } from "./ui";

import { StarterGallery } from "./StarterGallery";

import { RecentlyDeleted } from "./RecentlyDeleted";

interface Props {
  onOpen: (id: string) => void;
}

type Dialog =
  | { kind: "none" }
  | { kind: "new"; starter?: string }
  | { kind: "examples" }
  | { kind: "delete"; project: ProjectSummary }
  | { kind: "import-conflict"; raw: unknown; id: string; title: string }
  | { kind: "example-conflict"; example: ExampleInfo };

const count = (n: number, one: string, many: string) => `${String(n)} ${n === 1 ? one : many}`;
/** How many are compared, in the case's own word, and against how many criteria. */
const compared = (projectId: string, n: number) => VENTURE_CASES.includes(projectId) ? count(n, "company", "companies") : count(n, "alternative", "alternatives");
const criteria = (n: number) => count(n, "criterion", "criteria");

export function Dashboard({ onOpen }: Props) {
  const [list, setList] = useState<ProjectList | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [receipt, setReceipt] = useState<ProjectCopyReceipt | null>(null);
  const [dialog, setDialog] = useState<Dialog>({ kind: "none" });
  const fileInput = useRef<HTMLInputElement>(null);

  const [reloadKey, setReloadKey] = useState(0);
  const refresh = useCallback(() => {
    setReloadKey((k) => k + 1);
    return Promise.resolve();
  }, []);

  useEffect(() => {
    let alive = true;
    api
      .listProjects()
      .then((l) => {
        if (alive) {
          setList(l);
          setError(null);
        }
      })
      .catch((e: unknown) => {
        if (alive) setError(e instanceof ApiError ? e.message : String(e));
      });
    return () => {
      alive = false;
    };
  }, [reloadKey]);

  const [starters, setStarters] = useState<StarterTemplate[]>([]);
  useEffect(() => {
    let alive = true;
    api.starterTemplates().then((value) => { if (alive) setStarters(value); }).catch(() => undefined);
    return () => { alive = false; };
  }, []);

  const [examples, setExamples] = useState<ExampleInfo[]>([]);
  useEffect(() => {
    let alive = true;
    api.examples().then((value) => { if (alive) setExamples(value); }).catch(() => undefined);
    return () => { alive = false; };
  }, []);
  const exampleCards = START_PAGE_EXAMPLES.flatMap((card) => {
    const example = examples.find((ex) => ex.name === card.name);
    return example ? [{ ...card, example }] : [];
  });

  /** A finished example opens in Read. A session preference only. */
  const openExample = (ex: ExampleInfo, projectId: string) => {
    if (READ_FIRST_EXAMPLES.includes(ex.name)) chooseEditorView(projectId, "read");
    onOpen(projectId);
  };

  const fail = (e: unknown) => setError(e instanceof ApiError ? e.message : String(e));

  async function duplicate(p: ProjectSummary) {
    try {
      const doc = await api.duplicateProject(p.id);
      setMessage(`Created “${doc.project.title}”.`);
      await refresh();
    } catch (e) {
      fail(e);
    }
  }

  async function remove(p: ProjectSummary) {
    setDialog({ kind: "none" });
    try {
      await api.deleteProject(p.id);
      setMessage(`Moved “${p.title}” to the trash folder inside the project directory.`);
      await refresh();
    } catch (e) {
      fail(e);
    }
  }

  async function importFile(file: File) {
    let raw: unknown;
    try {
      raw = JSON.parse(await file.text());
    } catch {
      setError(`${file.name} is not valid JSON.`);
      return;
    }
    try {
      const doc = await api.importProject(raw, "error");
      setMessage(`Imported “${doc.project.title}”.`);
      setReceipt(doc.copy_receipt);
      await refresh();
    } catch (e) {
      if (e instanceof ApiError && e.code === "PROJECT_EXISTS") {
        const o = raw as { id?: string; title?: string };
        setDialog({ kind: "import-conflict", raw, id: o.id ?? "", title: o.title ?? file.name });
      } else {
        fail(e);
      }
    }
  }

  async function importAgain(raw: unknown) {
    setDialog({ kind: "none" });
    try {
      const doc = await api.importProject(raw, "new_id");
      setMessage(`Imported as a separate copy: “${doc.project.title}”.`);
      setReceipt(doc.copy_receipt);
      await refresh();
    } catch (e) {
      fail(e);
    }
  }

  async function addExample(ex: ExampleInfo, onConflict: "error" | "new_id") {
    try {
      const doc = await api.importExample(ex.name, onConflict);
      setDialog({ kind: "none" });
      openExample(ex, doc.project.id);
    } catch (e) {
      if (e instanceof ApiError && e.code === "PROJECT_EXISTS") {
        setDialog({ kind: "example-conflict", example: ex });
      } else {
        setDialog({ kind: "none" });
        fail(e);
      }
    }
  }

  async function openStartExample(ex: ExampleInfo) {
    try {
      const current = list ?? (await api.listProjects());
      if (current.projects.some((p) => p.id === ex.project_id)) {
        openExample(ex, ex.project_id);
        return;
      }
      const doc = await api.importExample(ex.name, "error");
      setDialog({ kind: "none" });
      openExample(ex, doc.project.id);
    } catch (e) {
      if (e instanceof ApiError && e.code === "PROJECT_EXISTS") {
        setDialog({ kind: "none" });
        openExample(ex, ex.project_id);
      } else {
        setDialog({ kind: "none" });
        fail(e);
      }
    }
  }

  return (
    <main className="dashboard">
      <section className="hero" aria-label="Start a screen">
        <h1>Screen companies for due diligence</h1>
        <p className="hero-lead">{PRODUCT_TAGLINE}</p>
        {(starters.length > 0 || exampleCards.length > 0) && (
          <div className="starter-cards">
            {exampleCards.map((card) => (
              <button
                key={card.name}
                type="button"
                className="starter-card"
                onClick={() => void openStartExample(card.example)}
              >
                <StarterIcon id={card.name} />
                <span className="starter-title">{card.title}</span>
                <span className="starter-desc">{card.tagline}</span>
              </button>
            ))}
            {startPageStarters(starters).map((t) => (
              <button
                key={t.id}
                type="button"
                className="starter-card"
                onClick={() => setDialog({ kind: "new", starter: t.id })}
              >
                <StarterIcon id={t.id} />
                <span className="starter-title">{t.title}</span>
                <span className="starter-desc">{STARTER_TAGLINES[t.id] ?? t.description}</span>
              </button>
            ))}
          </div>
        )}
        {starters.some((t) => !START_PAGE_STARTERS.includes(t.id)) && (
          <p className="hero-more">
            More starters:{" "}
            <button type="button" className="link" onClick={() => setDialog({ kind: "new" })}>
              New project…
            </button>
          </p>
        )}
      </section>
      <header className="page-header">
        <div>
          <h2>Projects</h2>
          <p className="muted">Decision models stored as JSON files on this computer.</p>
        </div>
        <div className="toolbar">
          <button type="button" className="primary" onClick={() => setDialog({ kind: "new" })}>
            New project…
          </button>
          <button type="button" onClick={() => fileInput.current?.click()}>
            Import file…
          </button>
          <button type="button" onClick={() => setDialog({ kind: "examples" })}>
            Examples…
          </button>
          <input
            ref={fileInput}
            type="file"
            accept=".json,application/json"
            hidden
            aria-label="Project file to import"
            onChange={(e) => {
              const f = e.target.files?.[0];
              e.target.value = "";
              if (f) void importFile(f);
            }}
          />
        </div>
      </header>

      {error && (
        <Banner kind="error" onDismiss={() => setError(null)}>
          {error}
        </Banner>
      )}
      {message && (
        <Banner kind="info" onDismiss={() => setMessage(null)}>
          {message}
        </Banner>
      )}
      {receipt && (
        <section className="panel" aria-label="Copy receipt">
          <p>
            The copy was stored under the new project ID <code>{receipt.copy_project_id}</code>,
            so its fingerprint differs from the imported file. If that file came from an evidence
            compilation or calculation bundle, keep this receipt with the bundle: it records that
            only the project ID changed, and is required to verify the copy against the bundle.
          </p>
          <button
            type="button"
            onClick={() =>
              saveDownload(
                new Blob([JSON.stringify(receipt, null, 2) + "\n"], { type: "application/json" }),
                `copy-receipt-${receipt.copy_project_id}.json`,
              )
            }
          >
            Download copy receipt
          </button>
          <button type="button" onClick={() => setReceipt(null)}>
            Dismiss
          </button>
        </section>
      )}
      {list && list.unreadable.length > 0 && (
        <Banner kind="warning">
          {list.unreadable.length} file(s) in the project folder could not be read and are not
          listed:{" "}
          {list.unreadable.map((u) => (
            <span key={u.file}>
              <code>{u.file}</code> ({u.error}){" "}
            </span>
          ))}
        </Banner>
      )}

      {list === null && !error && <p className="muted">Loading…</p>}
      {list?.projects.length === 0 && (
        <div className="empty">
          <h2>No projects yet</h2>
          <p>Create a new decision model, or add one of the bundled examples.</p>
        </div>
      )}
      {list && list.projects.length > 0 && (
        <div className="table-scroll"><table className="grid projects">
          <thead>
            <tr>
              <th>Title</th>
              <th className="num">Comparing</th>
              <th className="num">Criteria</th>
              <th>Status</th>
              <th>Modified</th>
              <th>
                <span className="sr-only">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {list.projects.map((p) => (
              <tr key={p.id}>
                <td>
                  <a
                    href={`#/p/${encodeURIComponent(p.id)}`}
                    className="project-link"
                    onClick={(e) => {
                      e.preventDefault();
                      onOpen(p.id);
                    }}
                  >
                    {p.title}
                  </a>
                  {p.description && <div className="muted small clip">{p.description}</div>}
                </td>
                <td className="num">{compared(p.id, p.alternatives)}</td>
                <td className="num">{criteria(p.leaves)}</td>
                <td>
                  {p.validation.ok ? (
                    <span className="pill ok">
                      Complete{p.validation.warnings ? ` · ${String(p.validation.warnings)} warning(s)` : ""}
                    </span>
                  ) : (
                    <>
                      {p.validation.errors > p.validation.unknown && (
                        <span className="pill bad">{p.validation.errors - p.validation.unknown} to fix</span>
                      )}
                      {p.validation.unknown > 0 && (
                        <span className="pill unknown" title="Unknown ratings are open questions, not errors.">
                          {p.validation.unknown} unknown
                        </span>
                      )}
                    </>
                  )}
                </td>
                <td>{formatDateTime(p.updated_at)}</td>
                <td className="actions">
                  <button type="button" onClick={() => onOpen(p.id)} aria-label={`Open ${p.title}`}>
                    Open
                  </button>
                  <button type="button" onClick={() => void duplicate(p)} aria-label={`Duplicate ${p.title}`}>
                    Duplicate
                  </button>
                  <a
                    className="button"
                    href={api.downloadUrl(p.id)}
                    download={`${p.id}.json`}
                    aria-label={`Download ${p.title}`}
                  >
                    Download
                  </a>
                  <button
                    type="button"
                    onClick={() => setDialog({ kind: "delete", project: p })}
                    aria-label={`Delete ${p.title}`}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table></div>
      )}

      <RecentlyDeleted reloadKey={reloadKey} onRestored={() => { void refresh(); }} />

      {dialog.kind === "new" && (
        <NewProjectDialog
          starter={dialog.starter}
          onClose={() => setDialog({ kind: "none" })}
          onCreated={(id) => {
            setDialog({ kind: "none" });
            onOpen(id);
          }}
        />
      )}
      {dialog.kind === "examples" && (
        <ExamplesDialog
          starters={EXAMPLES_WINDOW_STARTERS.flatMap((id) => starters.filter((t) => t.id === id))}
          onClose={() => setDialog({ kind: "none" })}
          onAdd={(ex) => void addExample(ex, "error")}
          onStarter={(id) => setDialog({ kind: "new", starter: id })}
        />
      )}
      {dialog.kind === "delete" && (
        <ConfirmDialog
          title="Delete project"
          danger
          confirmLabel="Delete"
          message={
            <>
              Delete <strong>{dialog.project.title}</strong>? The file is moved to a{" "}
              <code>.trash</code> folder inside the project directory. Restore it from Recently deleted.
            </>
          }
          onCancel={() => setDialog({ kind: "none" })}
          onConfirm={() => void remove(dialog.project)}
        />
      )}
      {dialog.kind === "import-conflict" && (
        <ConfirmDialog
          title="A project with this id already exists"
          confirmLabel="Import as a separate copy"
          message={
            <>
              <strong>{dialog.title}</strong> has the same id (<code>{dialog.id}</code>) as a stored
              project. The stored project is never overwritten by an import.
            </>
          }
          onCancel={() => setDialog({ kind: "none" })}
          onConfirm={() => void importAgain(dialog.raw)}
        />
      )}
      {dialog.kind === "example-conflict" && (
        <ConfirmDialog
          title="Example already added"
          confirmLabel="Add another copy"
          cancelLabel="Close"
          message={
            <>
              <strong>{dialog.example.title}</strong> is already in your projects.
            </>
          }
          extra={
            <button type="button" onClick={() => openExample(dialog.example, dialog.example.project_id)}>
              Open the existing one
            </button>
          }
          onCancel={() => setDialog({ kind: "none" })}
          onConfirm={() => void addExample(dialog.example, "new_id")}
        />
      )}
    </main>
  );
}

/** A display filter on the API's starter list: only the configured starters, in the configured
 * order. Every starter stays available in New project… → Starter gallery. */
export function startPageStarters(starters: readonly StarterTemplate[]): StarterTemplate[] {
  return START_PAGE_STARTERS.flatMap((id) => starters.filter((t) => t.id === id));
}

const STARTER_TAGLINES: Record<string, string> = {
  blank: "Start from an empty model",
  supplier_selection: "Cost, performance and risk",
  infrastructure_procurement: "Lifecycle cost, service and consent",
  venture_screening_study: "Eight real NZ startups, public information",
  venture_screening: "Evidence review, market models and a disclosed proxy",
};

/** Simple line icons for the starter cards; decorative only. */
function StarterIcon({ id }: { id: string }) {
  const paths: Record<string, string> = {
    blank: "M12 5v14M5 12h14",
    supplier_selection: "M3 7l9-4 9 4-9 4-9-4zm0 0v10l9 4 9-4V7M12 11v10",
    infrastructure_procurement: "M2 18h20M4 18V10M20 18V10M2 10c4-5 16-5 20 0M9 18v-5M15 18v-5",
    venture_screening_study: "M3 17l6-6 4 4 8-8M15 7h6v6",
    nz_venture_screening: "M3 17l6-6 4 4 8-8M15 7h6v6",
    venture_screening: "M7 3h7l5 5v13H7zM14 3v5h5M10 14l2 2 4-4",
    velocity_100k_winners_analyst_2026: "M4 20V10M10 20V6M16 20v-8M3 20h18M14 4h6M17 1v6",
  };
  return (
    <svg className="starter-icon" viewBox="0 0 24 24" aria-hidden="true">
      <path d={paths[id] ?? paths.blank} />
    </svg>
  );
}

function NewProjectDialog(props: { onClose: () => void; onCreated: (id: string) => void; starter?: string }) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [decisionMaker, setDecisionMaker] = useState("");
  const [template, setTemplate] = useState("blank");
  const [templates, setTemplates] = useState<TemplateInfo[]>([{ name: "blank" }]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .templates()
      .then(setTemplates)
      .catch(() => undefined);
  }, []);

  async function create() {
    if (title.trim() === "") {
      setError("Give the project a title.");
      return;
    }
    setBusy(true);
    try {
      const doc = await api.createProject({
        title: title.trim(),
        description,
        decision_maker: decisionMaker,
        method: "mavt",
        template,
      });
      props.onCreated(doc.project.id);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : String(e));
      setBusy(false);
    }
  }

  return (
    <Modal
      title="New project"
      onClose={props.onClose}
      footer={
        <>
          <button type="button" onClick={props.onClose}>
            Cancel
          </button>
          <button type="button" className="primary" disabled={busy} onClick={() => void create()}>
            Create
          </button>
        </>
      }
    >
      <h3>Create a blank or structure-only project</h3>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void create();
        }}
      >
        <Field label="Title" htmlFor="np-title">
          <input id="np-title" value={title} onChange={(e) => setTitle(e.target.value)} />
        </Field>
        <Field label="Description" htmlFor="np-desc">
          <textarea id="np-desc" rows={2} value={description} onChange={(e) => setDescription(e.target.value)} />
        </Field>
        <Field label="Decision maker" htmlFor="np-dm">
          <input id="np-dm" value={decisionMaker} onChange={(e) => setDecisionMaker(e.target.value)} />
        </Field>
        <Field
          label="Start from"
          htmlFor="np-template"
          hint="A template only supplies a criteria structure; alternatives, measurements and weights are always yours."
        >
          <select id="np-template" value={template} onChange={(e) => setTemplate(e.target.value)}>
            {templates.map((t) => (
              <option key={t.name} value={t.name}>
                {t.name === "blank" ? "Blank project" : `Template: ${t.name}`}
              </option>
            ))}
          </select>
        </Field>
        {error && <Banner kind="error">{error}</Banner>}
        <button type="submit" hidden />
      </form>
      <StarterGallery title={title} description={description} decisionMaker={decisionMaker} onOpen={props.onCreated}
        focusId={props.starter === "blank" ? undefined : props.starter}/>
    </Modal>
  );
}

// Reader-facing summaries; the example files keep their original descriptions, which exports pin.
const EXAMPLE_SUMMARIES: Record<string, string> = {
  infrastructure_procurement:
    "Four objectives with a three-level branch, a zero-rated criterion and two disagreeing preference profiles.",
  supplier_selection: "Cost, performance and risk of five suppliers.",
};

function ExamplesDialog(props: {
  starters: readonly StarterTemplate[];
  onClose: () => void;
  onAdd: (e: ExampleInfo) => void;
  /** A starter opens in New project…, as its start-page card does. */
  onStarter: (id: string) => void;
}) {
  const [examples, setExamples] = useState<ExampleInfo[] | null>(null);
  useEffect(() => {
    api
      .examples()
      .then(setExamples)
      .catch(() => setExamples([]));
  }, []);
  const current = (examples ?? []).filter((ex) => !HISTORICAL_EXAMPLES.includes(ex.name) && !READING_EXAMPLES.includes(ex.name));
  const readings = (examples ?? []).filter((ex) => READING_EXAMPLES.includes(ex.name));
  const historical = (examples ?? []).filter((ex) => HISTORICAL_EXAMPLES.includes(ex.name));
  const item = (ex: ExampleInfo) => (
    <li key={ex.name}>
      <div>
        <strong>{ex.title}</strong>
        <div className="muted small">
          {compared(ex.project_id, ex.alternatives)} · {criteria(ex.leaves)}
        </div>
        {(EXAMPLE_SUMMARIES[ex.name] ?? ex.description) && (
          <div className="small">{EXAMPLE_SUMMARIES[ex.name] ?? ex.description}</div>
        )}
      </div>
      <button type="button" className="primary" onClick={() => props.onAdd(ex)} aria-label={`Add to my projects: ${ex.title}`}>
        Add to my projects
      </button>
    </li>
  );
  return (
    <Modal
      title="Bundled examples"
      wide
      onClose={props.onClose}
      footer={
        <button type="button" onClick={props.onClose}>
          Close
        </button>
      }
    >
      {examples === null && <p className="muted">Loading…</p>}
      {examples?.length === 0 && (
        <p className="muted">
          No examples were found next to this installation (they live in the repository’s{" "}
          <code>examples</code> folder).
        </p>
      )}
      <ul className="example-list">
        {current.map(item)}
        {examples !== null && props.starters.map((t) => (
          <li key={t.id}>
            <div>
              <strong>{t.title}</strong>
              <div className="small">{STARTER_TAGLINES[t.id] ?? t.description}</div>
            </div>
            <button type="button" className="primary" onClick={() => props.onStarter(t.id)} aria-label={`Open ${t.title}`}>
              Open
            </button>
          </li>
        ))}
      </ul>
      {readings.length > 0 && (
        <details className="example-history">
          <summary>Other readings of a case ({readings.length})</summary>
          <p className="muted small">The same companies under other assumptions about their claims. The case itself already shows what they change.</p>
          <ul className="example-list">{readings.map(item)}</ul>
        </details>
      )}
      {historical.length > 0 && (
        <details className="example-history">
          <summary>Historical snapshots ({historical.length})</summary>
          <p className="muted small">Earlier builds of a case, kept for the record. They are not the current assessment.</p>
          <ul className="example-list">{historical.map(item)}</ul>
        </details>
      )}
    </Modal>
  );
}
