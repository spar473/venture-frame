import { WeightTrialGate, RESET_TRIAL } from "./WeightTrialGate";
import { useWeightTrial } from "../state/useWeightTrial";
import { chooseEditorView, consumeWorkedEntry, layerOf, viewIntent, viewOf, type EditorView } from "../state/viewMode";
import { EditorViewContext } from "../state/editorViewContext";
import { CompanyExplorer, type StudyEvidenceOffer, type SensitivityDestination } from "./CompanyExplorer";
import { IssueText, MessageText } from "./IssueText";
import { ProxyCriterionPanel } from "./ProxyCriterionPanel";
import type { ProxyInputs } from "../api/types";
import type { ModelComparison } from "../api/types";
import type { ExternalProposals } from "../api/types";
import { NO_DOWNLOAD_TEXT } from "./results/downloadText";
import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { api } from "../api/client";
import type { CalculationAssignment, EvidenceDossier, Issue, Meta, Operation, Project } from "../api/types";
import { buildCoverage, reconcileCoverageCell, type CoverageCell } from "../model/coverage";
import { blockingErrorsOf, parseIssuePath, tabForIssue, unknownsOf, type EditorTab } from "../model/issues";
import { isDirty } from "../model/session";
import { canonical, resolveContext, type AnalysisContext } from "../state/analysisContext";
import { useStructureWeights } from "../state/usePreviews";
import { AnalysisControls } from "./AnalysisControls";
import { ClassesPanel } from "./ClassesPanel";
import { ComparePanel } from "./ComparePanel";
import { OutrankingPanel } from "./OutrankingPanel";
import { PairwisePanel } from "./PairwisePanel";
import { QuestionsPanel } from "./QuestionsPanel";
import { EvidenceWorkspacePanel } from "./EvidenceWorkspacePanel";
import { DecisionRecordPanel, type DecisionState } from "./DecisionRecordPanel";
import { RequirementsPanel } from "./RequirementsPanel";
import { UncertaintyPanel } from "./UncertaintyPanel";
import { ElicitationPanel } from "./ElicitationPanel";
import { useEditorStore } from "../state/editorStore";
import { setLeaveGuard, workingName, type Place } from "../state/navigation";
import { LAYER_NAMES } from "../product";
import { ReadLayer } from "./read/ReadLayer";
import { WorkingsStrip } from "./WorkingsStrip";
import { ChangeNote } from "./workings/ChangeNote";
import type { WorkingLinks } from "./workings/links";
import { WorkingPage } from "./workings/WorkingPage";
import { DRAFT_TAB_IDS, DRAFT_TABS, type DraftTab } from "../state/unapplied";
import { AlternativesPanel } from "./AlternativesPanel";
import { CoverageMatrix } from "./CoverageMatrix";
import { Inspector } from "./Inspector";
import { MeasurementsPanel } from "./MeasurementsPanel";
import { DerivedMeasurementsPanel } from "./DerivedMeasurementsPanel";
import { ProjectPanel } from "./ProjectPanel";
import { ResultsPanel } from "./ResultsPanel";
import { ScenarioPanel } from "./ScenarioPanel";
import { ScopedAnalysis } from "../state/useScenarioAnalysis";
import { SensitivityPanel } from "./SensitivityPanel";
import type { DiagramWeights, TreePresentation } from "./ModelTree";
import { PresentationView } from "./PresentationView";
import { ReferenceCasesPanel } from "./ReferenceCasesPanel";
import { TreePanel } from "./TreePanel";
import { Banner, ConfirmDialog } from "./ui";
import { ValidationPanel } from "./ValidationPanel";
import { ValueFunctionEditor, type CandidateGuard } from "./ValueFunctionEditor";
import { WeightsPanel } from "./WeightsPanel";

// The sections are grouped into the four stages of a decision; method editors join Build when used.
const STAGES: { name: string; icon: string; tabs: { id: EditorTab; label: string }[] }[] = [
  { name: "Build", icon: "M4 20h16M6 20V9l6-5 6 5v11M10 20v-6h4v6", tabs: [
    { id: "project", label: "Project" },
    { id: "model", label: "Model" },
    { id: "alternatives", label: "Alternatives" },
    { id: "measurements", label: "Measurements" },
    { id: "weights", label: "Weights" },
    { id: "judgement", label: "Judgement" },
    { id: "requirements", label: "Requirements" },
    { id: "classes", label: "Classes" },
    { id: "uncertainty", label: "Uncertainty" },
    { id: "outranking", label: "Outranking" },
    { id: "pairwise", label: "Pairwise" },
  ] },
  { name: "Analyse", icon: "M4 20V10M10 20V4M16 20v-8M22 20H2", tabs: [
    { id: "results", label: "Results" },
    { id: "sensitivity", label: "Sensitivity" },
    { id: "scenarios", label: "Scenarios" },
    { id: "compare", label: "Compare" },
    { id: "references", label: "Reference cases" },
  ] },
  { name: "Evidence", icon: "M7 3h7l5 5v13H7zM14 3v5h5M10 14l2 2 4-4", tabs: [
    { id: "evidence", label: "Evidence" },
    { id: "questions", label: "Open Questions" },
  ] },
  { name: "Decide", icon: "M5 21V4M5 4h11l-2 4 2 4H5", tabs: [{ id: "decision", label: "Decision" }] },
];

const ANALYST_TABS = new Set<EditorTab>(["results", "sensitivity", "compare", "references", "evidence", "questions", "decision"]);

/** The Workings page an address names, or its first one. */
const workingsTab = (place: Place): EditorTab => STAGES.flatMap(stage => stage.tabs).map(t => t.id)
  .find(id => id === place.page && ANALYST_TABS.has(id)) ?? "results";

const placeKey = (place: Place | undefined): string => place ? JSON.stringify(place) : "";

interface Props {
  projectId: string;
  /** Where the address points inside this project; absent for the plain project address. */
  place?: Place;
  /** Puts a move between layers and pages in the address. The editor stays mounted. */
  onPlace?: (place: Place, options?: { replace?: boolean }) => void;
  onClose: () => void;
  onOpenOther: (id: string) => void;
}

function isTextTarget(t: EventTarget | null): boolean {
  return t instanceof HTMLInputElement || t instanceof HTMLTextAreaElement || t instanceof HTMLSelectElement;
}

/** Engine weights for the canvas and presentation, requested only while one of them shows them. */
function StructureWeights({ project, context, enabled, children }: {
  project: Project; context: AnalysisContext; enabled: boolean; children: (weights: DiagramWeights) => ReactNode;
}) {
  const request = useStructureWeights(project, context, enabled);
  const profile = project.weight_profiles.find((p) => p.id === context.resolvedProfileId)?.name;
  const scenario = project.scenarios.find((s) => s.id === context.scenarioId)?.name;
  const weights: DiagramWeights = !enabled ? { status: "off" }
    : request.status === "loading" ? { status: "loading" }
      : request.status === "error" ? { status: "error", message: request.message }
        : request.result.weights_ready
          ? { status: "ready", preview: request.result, context: `profile ${profile ?? "none"} · ${scenario ? `scenario ${scenario}` : "base model"}` }
          : { status: "incomplete" };
  return <>{children(weights)}</>;
}

export function EditorScreen({ projectId, place, onPlace, onClose, onOpenOther }: Props) {
  const { store, state } = useEditorStore(projectId);
  const [initialView] = useState(() => viewIntent(projectId));
  const [view, setView] = useState<EditorView>(place ? viewOf(place.layer) : initialView.view);
  const [viewResolved, setViewResolved] = useState(!initialView.entry || place !== undefined);
  const [tab, setSelectedTab] = useState<EditorTab>(place?.layer === "workings" ? workingsTab(place) : view === "analyst" ? "results" : "model");
  // The address is followed when it changes under the editor (Back, Forward, a link), and not when
  // the editor itself just moved it. Edit has no page in its address, so its last tab is kept here.
  const [followed, setFollowed] = useState(() => placeKey(place));
  const [sensitivityDestination, setSensitivityDestination] = useState<(SensitivityDestination & { key: number }) | null>(null);
  const [editTab, setEditTab] = useState<EditorTab>("model");
  if (placeKey(place) !== followed) {
    setFollowed(placeKey(place));
    if (place) {
      if (place.item) setSensitivityDestination(null); // a link names its own rating: drop the weight an earlier one set
      setView(viewOf(place.layer));
      setSelectedTab(place.layer === "workings" ? workingsTab(place) : editTab);
    }
  }
  useEffect(() => { if (place) chooseEditorView(projectId, viewOf(place.layer)); }, [projectId, place]);
  // Read always has its own address, so a link followed from it can come back to it.
  useEffect(() => { if (!place && view === "read" && viewResolved) onPlace?.({ layer: "read" }, { replace: true }); }, [place, view, viewResolved, onPlace]);
  const move = useCallback((from: EditorView, fromTab: EditorTab, to: EditorView, toTab: EditorTab) => {
    if (!onPlace) return;
    const go = (next: Place, options?: { replace?: boolean }) => { setFollowed(placeKey(next)); onPlace(next, options); };
    const at = (layer: EditorView, page: EditorTab): Place => layer === "analyst" && page !== "results" ? { layer: "workings", page } : { layer: layerOf(layer) };
    if (from === to) {
      // Pages inside Workings share one history entry, so Back leaves Workings in one step.
      if (to === "analyst" && (fromTab !== toTab || workingName(place) || place?.item)) go({ ...at(to, toTab), ...(place?.partner && { partner: place.partner }), ...(place?.from && { from: place.from }) }, { replace: true });
      return;
    }
    // A plain project address opens the layer last used, so name the one being left before moving on.
    if (from === "builder") setEditTab(fromTab);
    if (!place) go(at(from, fromTab), { replace: true });
    if (to === "read" && place?.from?.layer === "read") go({ ...place.from, ...(place.partner && { partner: place.partner }) });
    else go({ ...at(to, toTab), ...(to === "analyst" && { from: { layer: layerOf(from) } }) });
  }, [onPlace, place]);
  // Routes from a repair action make its editor available without changing the project.
  const setTab = useCallback((destination: EditorTab) => {
    const next = ANALYST_TABS.has(destination) ? view : "builder";
    if (next !== view) {
      setView("builder"); chooseEditorView(projectId, "builder");
    }
    setSelectedTab(destination); move(view, tab, next, destination);
  }, [projectId, view, tab, move]);
  const selectView = (next: EditorView) => {
    const page = next === "analyst" && !ANALYST_TABS.has(tab) ? "results" : tab;
    setView(next); chooseEditorView(projectId, next);
    setSelectedTab(page); move(view, tab, next, page);
  };
  useEffect(() => {
    if (viewResolved && initialView.entry) {
      chooseEditorView(projectId, view); consumeWorkedEntry(projectId);
    }
  }, [projectId, viewResolved, view, initialView.entry]);
  const [treePresentation, setTreePresentation] = useState<TreePresentation>({ mode: "canvas", collapsed: new Set() });
  const [goalSelected, setGoalSelected] = useState(false);
  const [focusTitleKey, setFocusTitleKey] = useState(0);
  const [focusNameKey, setFocusNameKey] = useState(0);
  // A link into Workings carries its partner: show the reading the link came from, the saved method
  // and base model under that partner. Changes made in Workings then stand until the next link.
  const arrival = place?.layer === "workings" && place.partner ? place.partner : null, loaded = state.status === "ready";
  useEffect(() => {
    if (!arrival || !loaded) return;
    const standard = store.getState().session?.draft.project.weight_profiles[0]?.id; // named "(default)" there
    store.selectAnalysis({ profileId: arrival === standard ? null : arrival, scenarioId: null, method: null, parameters: null });
  }, [store, arrival, loaded]);
  // A link to a change of weight opens Sensitivity on that rating, with a method it can vary.
  const varied = place?.layer === "workings" && place.page === "sensitivity" && place.item ? place.rating ?? null : null;
  useEffect(() => {
    if (!varied || !loaded) return;
    store.selectAnalysis({ criterionId: varied, method: store.getState().session?.draft.project.sorting ? "mavt_sorting" : "mavt", parameters: null });
  }, [store, varied, loaded]);
  const selectedId = state.analysis.criterionId;
  const setSelectedId = useCallback((criterionId: string | null) => { setGoalSelected(false); setFocusNameKey(0); store.selectAnalysis({ criterionId }); }, [store]);
  const nameFocusSequence = useRef(0);
  const [focusCell, setFocusCell] = useState<{ alternativeId: string; criterionId: string } | null>(null);
  const [coverageSelection, setCoverageSelection] = useState<CoverageCell | null>(null);
  const [coverageFocusKey, setCoverageFocusKey] = useState(0);
  const [coverageReturn, setCoverageReturn] = useState(false);
  // Canvas destinations and presentation: transient view state, never project data or history.
  const focusSequence = useRef(0);
  const [focusSetupKey, setFocusSetupKey] = useState(0);
  const [weightsFocus, setWeightsFocus] = useState<{ id: string | null; key: number } | null>(null);
  const [alternativeFocus, setAlternativeFocus] = useState<{ id: string; key: number } | null>(null);
  const [showWeights, setShowWeights] = useState(true);
  const [presenting, setPresenting] = useState(false);
  const presentButton = useRef<HTMLButtonElement>(null);
  const wasPresenting = useRef(false);
  useEffect(() => {
    if (wasPresenting.current && !presenting) presentButton.current?.focus();
    wasPresenting.current = presenting;
  }, [presenting]);
  const editWeights = useCallback((groupId: string | null) => {
    setWeightsFocus({ id: groupId, key: ++focusSequence.current }); setTab("weights");
  }, [setTab]);
  const editAlternative = useCallback((id: string) => {
    setAlternativeFocus({ id, key: ++focusSequence.current }); setTab("alternatives");
  }, [setTab]);
  const [meta, setMeta] = useState<Meta | null>(null);
  const [evidenceDossier, setEvidenceDossier] = useState<EvidenceDossier | null>(null);
  const [studyEvidence, setStudyEvidence] = useState<StudyEvidenceOffer | null>(null);
  const sensitivitySequence = useRef(0);
  const [proxyInputs, setProxyInputs] = useState<ProxyInputs | null>(null);
  const [proxyDirty, setProxyDirty] = useState(false);
  const proxyDirtyRef = useRef(false);
  const proxyDirtyChanged = useCallback((value: boolean) => { proxyDirtyRef.current = value; setProxyDirty(value); }, []);
  const [modelComparison, setModelComparison] = useState<ModelComparison | null>(null);
  const [proposalWorkspace, setProposalWorkspace] = useState<ExternalProposals | null>(null);
  const [evidenceDirty, setEvidenceDirty] = useState(false);
  const evidenceDirtyRef = useRef(false);
  const evidenceDirtyChanged = useCallback((value: boolean) => { evidenceDirtyRef.current = value; setEvidenceDirty(value); }, []);
  // A previewed decision record that has not been exported is protected like unexported reviews.
  const [decisionDirty, setDecisionDirty] = useState(false);
  const [recorded, setRecorded] = useState<DecisionState>({ status: "loading" });
  const decisionDirtyRef = useRef(false);
  const decisionDirtyChanged = useCallback((value: boolean) => { decisionDirtyRef.current = value; setDecisionDirty(value); }, []);
  // Unexported calculation history is protected the same way: Save stores the project only.
  const [calculationDirty, setCalculationDirty] = useState(false);
  const calculationDirtyRef = useRef(false);
  const calculationDirtyChanged = useCallback((value: boolean) => { calculationDirtyRef.current = value; setCalculationDirty(value); }, []);

  useEffect(() => {
    api
      .meta()
      .then(setMeta)
      .catch(() => undefined);
  }, []);

  // A draft that has not been applied keeps its tab mounted, so the typed work survives other tabs.
  const [unapplied, setUnapplied] = useState<readonly DraftTab[]>([]);
  const unappliedRef = useRef(unapplied);
  const onUnapplied = useMemo(() => {
    const report = (id: DraftTab) => (value: boolean) => {
      if (unappliedRef.current.includes(id) === value) return;
      unappliedRef.current = DRAFT_TAB_IDS.filter((t) => t === id ? value : unappliedRef.current.includes(t));
      setUnapplied(unappliedRef.current);
    };
    return Object.fromEntries(DRAFT_TAB_IDS.map((id) => [id, report(id)])) as Record<DraftTab, (value: boolean) => void>;
  }, []);

  const [functionEditor, setFunctionEditor] = useState(false);
  const [editorScenario, setEditorScenario] = useState<string | null>(null);
  const [candidateDirty, setCandidateDirty] = useState(false);
  const candidateGuard = useRef<CandidateGuard | null>(null);
  const onCandidateGuard = useCallback((guard: CandidateGuard | null) => {
    candidateGuard.current = guard; setCandidateDirty(guard?.dirty ?? false);
  }, []);
  const saveCurrent = useCallback(async () => {
    if (proxyDirtyRef.current) { setTab("compare"); return false; }
    if (evidenceDirtyRef.current) { setTab("evidence"); return false; }
    if (decisionDirtyRef.current) { setTab("decision"); return false; }
    if (calculationDirtyRef.current) { setTab("measurements"); return false; }
    if (candidateGuard.current?.dirty && !await candidateGuard.current.commit()) return false;
    const outcome = await store.save();
    return outcome === "saved" || outcome === "nothing-to-save";
  }, [store, setTab]);
  const session = state.session;
  if (session && !viewResolved) {
    const next = initialView.entry?.fingerprint === session.draft.fingerprint ? "analyst" : initialView.preference;
    setView(next); setSelectedTab(next === "analyst" ? "results" : "model"); setViewResolved(true);
  }
  const coverage = useMemo(() => session ? buildCoverage(session.draft.project, session.draft.validation) : null,
    [session?.draft]); // eslint-disable-line react-hooks/exhaustive-deps
  const coverageCell = coverage ? reconcileCoverageCell(coverage, coverageSelection) : null;
  // Clear on the accepted revision itself. Undo may restore data, but cannot resurrect selection.
  if (coverageSelection && !coverageCell) { setCoverageSelection(null); setCoverageReturn(false); setFocusCell(null); }
  const dirty = proxyDirty || evidenceDirty || decisionDirty || calculationDirty || candidateDirty || (session ? isDirty(session) : false);
  const context = useMemo(() => session ? resolveContext(session.draft.project, session.draft.fingerprint, state.analysis) : null,
    [session, state.analysis]);
  const downloadText = useState(NO_DOWNLOAD_TEXT);
  const trial = useWeightTrial(canonical({ fingerprint: context?.fingerprint, configuration: context?.configuration, dossier: evidenceDossier }));

  // Leaving the editor (Close, browser back, a typed address) is confirmed while dirty, and while an
  // edit is still on its way to the server: it would be lost without a question.
  useEffect(() => {
    if (!session) return;
    setLeaveGuard({
      title: session.draft.project.title,
      isDirty: () => {
        const { session: s, pending } = store.getState();
        return pending > 0 || unappliedRef.current.length > 0 || proxyDirtyRef.current || evidenceDirtyRef.current || decisionDirtyRef.current || calculationDirtyRef.current || (candidateGuard.current?.dirty ?? false) || (s ? isDirty(s) : false);
      },
      save: () => {
        const first = unappliedRef.current[0]; // only the user can decide to apply or cancel it
        if (first) { setTab(first); return Promise.resolve(false); }
        return saveCurrent();
      },
    });
    return () => setLeaveGuard(null);
  }, [store, saveCurrent, setTab, session?.draft.project.title]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!dirty && unapplied.length === 0 && state.pending === 0) return;
    const handler = (e: BeforeUnloadEvent) => {
      e.preventDefault(); // asks the browser to confirm leaving the page
    };
    window.addEventListener("beforeunload", handler);
    return () => window.removeEventListener("beforeunload", handler);
  }, [dirty, unapplied, state.pending]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (!(e.metaKey || e.ctrlKey) || e.altKey || presenting) return;
      const key = e.key.toLowerCase();
      if (view !== "builder") { // only Edit changes anything; the browser's own page save is no use here either
        if (key === "s") e.preventDefault();
        return;
      }
      if (key === "s") {
        e.preventDefault();
        // A field stores its text when it is left. Leave it for a moment, so that what is on the
        // screen is what gets saved.
        const field = document.activeElement;
        if (field instanceof HTMLElement && isTextTarget(field)) { field.blur(); field.focus(); }
        void saveCurrent();
      } else if (key === "z" && !isTextTarget(e.target) && !functionEditor) {
        e.preventDefault();
        void (e.shiftKey ? store.redo() : store.undo());
      } else if (key === "y" && !isTextTarget(e.target) && !functionEditor) {
        e.preventDefault();
        void store.redo();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [store, saveCurrent, functionEditor, presenting, view]);

  const apply = useCallback((ops: Operation[]) => store.apply(ops), [store]);
  // A reviewed calculation is applied as one batch, hence one undo step; the panel checks the result.
  const applyCalculated = useCallback(async (assignments: CalculationAssignment[]) => {
    const ok = await store.apply(assignments.map(a => ({ op: "set_performance" as const, alternative_id: a.alternative_id, criterion_id: a.criterion_id, value: a.value })));
    return ok ? store.getState().session?.draft.fingerprint ?? null : null;
  }, [store]);

  const manageProfile = useCallback(async (operation: Operation) => {
    const before = new Set(store.getState().session?.draft.project.weight_profiles.map((p) => p.id));
    if (!await store.apply([operation])) return false;
    const current = store.getState().session?.draft.project;
    if (operation.op === "create_weight_profile" || operation.op === "duplicate_weight_profile") {
      const added = current?.weight_profiles.find((p) => !before.has(p.id));
      if (added) store.selectAnalysis({ profileId: added.id });
    } else if (operation.op === "remove_weight_profile") {
      store.selectAnalysis({ profileId: operation.replacement_profile_id ?? null });
    }
    return true;
  }, [store]);

  const manageScenario = useCallback(async (operation: Operation) => {
    const before = new Set(store.getState().session?.draft.project.scenarios.map(s=>s.id));
    if(!await store.apply([operation]))return false;
    if(operation.op === "create_scenario" || operation.op === "duplicate_scenario") {
      const added=store.getState().session?.draft.project.scenarios.find(s=>!before.has(s.id));
      if(added)store.selectAnalysis({scenarioId:added.id});
    } else if(operation.op === "remove_scenario") {
      store.selectAnalysis({scenarioId:operation.replacement_scenario_id ?? null});
    }
    return true;
  },[store]);

  const addCriterion = useCallback(
    async (parentId: string | null, position: number | null, discard: boolean) => {
      const before = new Set(store.getState().session?.draft.project.criteria.map((n) => n.id));
      const ok = await store.apply([
        {
          op: "add_criterion",
          name: "New criterion",
          parent_id: parentId,
          position,
          discard_leaf_data: discard,
        },
      ]);
      if (!ok) return;
      const added = store
        .getState()
        .session?.draft.project.criteria.find((n) => !before.has(n.id));
      if (added) {
        setSelectedId(added.id);
        setFocusNameKey(++nameFocusSequence.current);
      }
    },
    [store, setSelectedId],
  );

  const goToIssue = useCallback((issue: Issue) => {
    const target = parseIssuePath(issue.path);
    setTab(tabForIssue(issue));
    if (target.kind === "scenario") store.selectAnalysis({scenarioId:target.id});
    if (target.kind === "criterion") { setSelectedId(target.id); setFocusSetupKey(++focusSequence.current); }
    if (target.kind === "performance") {
      const cell = { alternativeId: target.alternativeId, criterionId: target.criterionId };
      if (coverage && reconcileCoverageCell(coverage, cell)) {
        setCoverageSelection(cell); setCoverageReturn(true); setSelectedId(target.criterionId);
      }
      setFocusCell(cell);
      const node = coverage?.tree.byId.get(target.criterionId);
      if (node && (!node.scale || !node.value_function)) {
        setSelectedId(node.id); setFocusSetupKey(++focusSequence.current); setTab("model");
      }
    }
  }, [coverage, setSelectedId, store, setTab]);

  const selectedNode = useMemo(
    () => session?.draft.project.criteria.find((n) => n.id === selectedId) ?? null,
    [session, selectedId],
  );

  if (state.status === "loading") {
    return (
      <div className="editor-loading" role="status">
        Loading project…
      </div>
    );
  }
  if (state.status === "error" || !session || !context) {
    return (
      <main className="dashboard">
        <Banner kind="error">
          {state.loadError?.code === "PROJECT_NOT_FOUND"
            ? "This project does not exist (it may have been deleted)."
            : (state.loadError?.message ?? "The project could not be opened.")}
        </Banner>
        <p>
          <button type="button" onClick={onClose}>
            Back to projects
          </button>
        </p>
      </main>
    );
  }

  const { project, validation } = session.draft;
  const busy = state.pending > 0 || state.saving;
  // Method-specific editors appear only when the viewed method uses them or the project holds their section.
  const viewedMethod = meta?.methods.find((m) => m.name === context.configuration.method);
  const showClasses = Boolean(project.sorting) || Boolean(viewedMethod?.capabilities.includes("classes"));
  const showUncertainty = Boolean(project.smaa) || Boolean(viewedMethod?.capabilities.includes("acceptability"));
  const showOutranking = Boolean(project.promethee) || Boolean(viewedMethod?.capabilities.includes("flows"));
  const showPairwise = Boolean(project.ahp) || Boolean(viewedMethod?.capabilities.includes("consistency"));
  // A method editor opened from elsewhere (for example a comparison column's link) shows its tab too.
  const shown = (id: EditorTab) => (view === "builder" || ANALYST_TABS.has(id)) && (id === tab || unapplied.some((t) => t === id) ||
    ((id !== "classes" || showClasses) && (id !== "uncertainty" || showUncertainty) &&
    (id !== "outranking" || showOutranking) && (id !== "pairwise" || showPairwise)));
  // While presenting or reading, only panels that hold unfinished work stay mounted.
  const working = view === "analyst" ? workingName(place) : null;
  const openTab = presenting || view === "read" || working ? null : tab;
  const about = view === "analyst" && project.alternatives.some(a => a.id === place?.item) ? place?.item : undefined;
  const rated = about && project.criteria.some(c => c.id === place?.rating) ? place?.rating : undefined;
  const behind = (page: string, item?: string, rating?: string) => onPlace?.({ layer: "workings", page, ...(item && { item }), ...(item && rating && { rating }),
    ...(place?.partner && { partner: place.partner }), ...(place?.from && { from: place.from }) }, { replace: true });
  const workingLinks: WorkingLinks = { points: id => behind("points", id), reruns: id => behind("reruns", id),
    weight: (id, rating) => behind("sensitivity", id, rating), source: (id, rating) => behind("evidence", id, rating) };
  const lookedAt = about ?? (place?.from?.page === "company" ? place.from.item : undefined);
  const draftTab = (id: DraftTab, panel: ReactNode) => (openTab === id || unapplied.includes(id)) &&
    <div hidden={openTab !== id}>{panel}</div>;
  const notApplied = unapplied.map((id) => DRAFT_TABS[id]).join(", ");
  // Workings changes nothing, so a change asked for there is made, and seen, in Edit.
  const useMethodAsDefault = () => { if (view === "analyst") selectView("builder"); void apply([{ op: "set_analysis_method", method: context.configuration.method }]); };
  const selectCoverage = (cell: CoverageCell) => {
    setCoverageSelection(current => current?.alternativeId === cell.alternativeId && current.criterionId === cell.criterionId ? current : cell);
    if (selectedId !== cell.criterionId) setSelectedId(cell.criterionId);
  };
  const setupCriterion = (id: string) => {
    setSelectedId(id); setFocusSetupKey(++focusSequence.current); setTab("model");
  };
  const openCoverage = (cell: CoverageCell) => {
    setCoverageReturn(true);
    const node = coverage?.tree.byId.get(cell.criterionId);
    if (!node?.scale || !node.value_function) setupCriterion(cell.criterionId);
    else { setFocusCell({ ...cell }); setTab("measurements"); }
  };
  const returnToCoverage = () => {
    setTab("model"); setTreePresentation(p => ({ ...p, mode: "canvas" }));
    setFocusSetupKey(0); setFocusNameKey(0);
    setCoverageReturn(false); setCoverageFocusKey(k => k + 1);
  };
  const openCoverageAlternative = (id: string) => {
    const criterionId = coverageCell?.criterionId ?? coverage?.leaves[0]?.id;
    if (criterionId) { selectCoverage({ alternativeId: id, criterionId }); setCoverageReturn(true); }
    editAlternative(id);
  };
  // A configured leaf opens its value-function editor; an unconfigured one leads to its setup.
  const editFunction = (id: string) => {
    const node = project.criteria.find((n) => n.id === id);
    setSelectedId(id);
    if (node?.scale && node.value_function) { setEditorScenario(null); setFunctionEditor(true); }
    else setFocusSetupKey(++focusSequence.current);
  };

  const presentationScreen = (
      <div className="editor presenting">
        <StructureWeights project={project} context={context} enabled={showWeights}>{(weights) =>
          <PresentationView project={project} validation={validation} context={context} fingerprint={session.draft.fingerprint}
            dirty={dirty} presentation={treePresentation} onPresentation={setTreePresentation} weights={weights}
            onExit={() => setPresenting(false)} workspaceDossier={evidenceDossier}/>}
        </StructureWeights>
      </div>
  );

  return (
    <EditorViewContext value={view}>
    <WeightTrialGate value={{ active: trial.active, generation: trial.generation, reset: trial.reset }}>
    <CompanyExplorer project={project} context={context} dossier={evidenceDossier} studyEvidence={studyEvidence} blocked={trial.active}
      onSensitivity={destination => {
        setSensitivityDestination({ ...destination, key: ++sensitivitySequence.current });
        store.selectAnalysis({ criterionId: destination.criterionId, profileId: destination.context.profileId,
          scenarioId: destination.context.scenarioId, method: project.sorting ? "mavt_sorting" : "mavt", parameters: null });
        setTab("sensitivity"); setPresenting(false);
      }}>
    <EvidenceWorkspacePanel project={project} fingerprint={context.fingerprint} active={tab === "evidence" && !presenting && !working} focus={view === "analyst" && place?.page === "evidence" && place.item && place.rating ? { companyId: place.item, criterionId: place.rating } : null}
            onStudyEvidence={setStudyEvidence} onDossier={setEvidenceDossier} onProposals={setProposalWorkspace} onDirty={evidenceDirtyChanged} onMeasurement={(alternativeId, criterionId) => {
              setFocusCell({ alternativeId, criterionId }); setTab("measurements");
            }} renderWorkspace={evidenceWorkspace => <>
    {presenting && presentationScreen}
    {view === "read" && !presenting && <ReadLayer project={project} fingerprint={session.draft.fingerprint} place={place ?? { layer: "read" }}
      dossier={evidenceDossier} recorded={recorded} unsaved={dirty || unapplied.length > 0} onPlace={(next, options) => onPlace?.(next, options)}/>}
    {/* Kept mounted while presenting or reading, so work that is not yet applied or exported survives it. */}
    <div className="editor" data-layer={layerOf(view)} hidden={presenting || view === "read"}>
      {view === "analyst" && <WorkingsStrip project={project} from={place?.from} onBack={() => { if (place?.from) selectView(viewOf(place.from.layer)); }}/>}
      <header className="appbar editor-bar">
        <button type="button" className="link back" onClick={onClose}>
          ← Projects
        </button>
        <h1 className="project-title" title={project.title}>
          {project.title}
        </h1>
        <span
          className={`save-state ${dirty || notApplied ? "dirty" : "clean"}`}
          role="status"
          data-testid="save-state"
          aria-live="polite"
        >
          {state.saving ? "Saving…" : candidateDirty ? "● Pending candidate (not applied)" : dirty ? `● Unsaved changes${notApplied && `; not applied yet: ${notApplied}`}` : notApplied ? `● Not applied yet: ${notApplied}` : "All changes saved"}
        </span>
        <span className="spacer" />
          <div className="editor-view" role="group" aria-label="Workspace view">
            <button type="button" aria-pressed={view === "read"} onClick={() => selectView("read")}>{LAYER_NAMES.read}</button>
            <button type="button" aria-pressed={view === "analyst"} onClick={() => selectView("analyst")}>{LAYER_NAMES.analyst}</button>
            <button type="button" aria-pressed={view === "builder"} onClick={() => selectView("builder")}>{LAYER_NAMES.builder}</button>
          </div>

        <button type="button" disabled={view === "analyst" || session.past.length === 0 || busy || functionEditor} onClick={() => void store.undo()} title="Undo (Ctrl/⌘+Z)">
          Undo
        </button>
        <button type="button" disabled={view === "analyst" || session.future.length === 0 || busy || functionEditor} onClick={() => void store.redo()} title="Redo (Ctrl/⌘+Shift+Z)">
          Redo
        </button>
        <button type="button" className="primary" disabled={view === "analyst" || !dirty || busy} onClick={() => void saveCurrent()} title={view === "analyst" ? "Workings changes nothing: save in Edit" : "Save (Ctrl/⌘+S)"}>
          Save
        </button>
      </header>

      {state.notice && (
        <Banner kind={state.notice.kind === "error" ? "error" : "info"} onDismiss={() => store.dismissNotice()}>
          {state.notice.code ? <IssueText code={state.notice.code} message={state.notice.message.startsWith(`${state.notice.code}:`) ? state.notice.message.slice(state.notice.code.length + 1).trimStart() : state.notice.message}/> : <MessageText message={state.notice.message}/>}
        </Banner>
      )}

      {view === "analyst" && blockingErrorsOf(validation).length > 0 && <Banner kind="warning">
        This model is incomplete — <button type="button" onClick={() => selectView("builder")}>switch to Edit to fix it</button>.
      </Banner>}
      {view === "analyst" && blockingErrorsOf(validation).length === 0 && unknownsOf(validation).length > 0 && <Banner kind="info">
        {unknownsOf(validation).length === 1 ? "One rating is" : `${String(unknownsOf(validation).length)} ratings are`} unknown: evidence needed.
        Results shows the range each alternative could reach; <button type="button" className="link" onClick={() => setTab("questions")}>Open Questions</button> lists what to find out.
      </Banner>}
      {view !== "read" && <AnalysisControls onOpenTab={setTab} project={project} context={context} disabled={busy} onSelect={(patch) => store.selectAnalysis(patch)}
        methods={meta?.methods} onUseMethodAsDefault={useMethodAsDefault} />}
      {project.description.startsWith("Illustrative starter inputs require your review;") && <Banner kind="info">Illustrative starter inputs require your review. Carried human acceptances and saved runs were cleared; keep the exported lineage receipt and sidecars.</Banner>}
      {state.anchorReview && <div className="banner warning" role="status">
        Preference ranges changed. {validation.issues.some((i) => i.code === "LOCAL_ANCHORS") && <>Local anchors depend on measurements and alternatives. </>}
        Review swing judgements over the applicable worst-to-best ranges.
        <button type="button" onClick={() => setTab("weights")}>Review swing judgements</button>
        <button type="button" onClick={() => store.acknowledgeAnchorReview()}>I have reviewed the swing judgements</button>
      </div>}
      <div className="editor-body">
        <div className="editor-side">
          <nav className="stage-nav" aria-label="Editor sections">
            {view === "analyst" && onPlace && <div className="stage">
              <h2 className="stage-name"><svg className="stage-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h14v16H5zM8 9h8M8 13h8M8 17h4"/></svg>Behind the pages</h2>
              <div className="working-nav">
                <button type="button" aria-current={working === "points" ? "page" : undefined} onClick={() => behind("points", lookedAt)}>Points</button>
                <button type="button" aria-current={working === "reruns" ? "page" : undefined} onClick={() => behind("reruns", lookedAt)}>Re-runs</button>
              </div>
            </div>}
            {STAGES.filter(stage => stage.tabs.some(t => shown(t.id))).map((stage) => (
              <div key={stage.name} className="stage">
                <h2 className="stage-name" id={`stage-${stage.name}`}>
                  <svg className="stage-icon" viewBox="0 0 24 24" aria-hidden="true"><path d={stage.icon} /></svg>
                  {stage.name}
                </h2>
                <div role="tablist" aria-labelledby={`stage-${stage.name}`} aria-orientation="vertical">
                  {stage.tabs.filter((t) => shown(t.id)).map((t) => (
                    <button
                      key={t.id}
                      type="button"
                      role="tab"
                      id={`tab-${t.id}`}
                      aria-selected={!working && tab === t.id}
                      aria-controls="tabpanel"
                      className={!working && tab === t.id ? "active" : ""}
                      onClick={() => {
                        setWeightsFocus(null); setAlternativeFocus(null);
                        if (t.id === "model" && coverageReturn && coverageCell) returnToCoverage(); else setTab(t.id);
                      }}
                    >
                      {t.label}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </nav>
          <ValidationPanel report={validation} onGo={goToIssue} project={project} />
        </div>
        <main className="editor-main">
        {working && !presenting && <div className="tabpanel"><WorkingPage page={working} project={project} context={context} companyId={about} dossier={evidenceDossier} links={workingLinks}/></div>}
        <div className="tabpanel" id="tabpanel" role="tabpanel" aria-labelledby={`tab-${tab}`} hidden={working !== null}>
          {trial.active && <p className="note">What-if, not saved. Other views use saved weights. Company details: {RESET_TRIAL}</p>}
          {coverageReturn && coverageCell && <p><button type="button" onClick={returnToCoverage}>Return to coverage</button></p>}
          {openTab === "project" && <ProjectPanel project={project} apply={apply} />}
          {openTab === "model" && (
            <div className={`split model-workspace ${treePresentation.mode}`}>
              <StructureWeights project={project} context={context} enabled={treePresentation.mode === "canvas" && showWeights}>{(weights) =>
                <TreePanel
                  project={project}
                  validation={validation}
                  selectedId={selectedId}
                  busy={busy}
                  onSelect={setSelectedId}
                  onAdd={addCriterion}
                  apply={apply}
                  presentation={treePresentation}
                  onPresentation={setTreePresentation}
                  onEdit={() => setFocusNameKey(++nameFocusSequence.current)}
                  onGoal={() => { store.selectAnalysis({ criterionId: null }); setGoalSelected(true); setFocusTitleKey(k => k + 1); }}
                  goalSelected={goalSelected && selectedId === null}
                  diagram={{ profileId: context.resolvedProfileId, weights, onEditWeights: editWeights, onEditFunction: editFunction,
                    selectedAlternativeId: coverageCell?.alternativeId,
                    onEditAlternative: openCoverageAlternative, onAddAlternatives: () => setTab("alternatives") }}
                  viewExtras={<>
                    <button type="button" aria-pressed={showWeights} onClick={() => setShowWeights((v) => !v)}>Show weights</button>
                    <button type="button" ref={presentButton} onClick={() => setPresenting(true)}>Present</button>
                  </>}
                />}
              </StructureWeights>
              {goalSelected && selectedId === null ? <ProjectPanel project={project} apply={apply} focusTitleKey={focusTitleKey} busy={busy} /> : <Inspector
                project={project}
                context={context}
                node={selectedNode}
                meta={meta}
                validation={validation}
                apply={apply}
                busy={busy}
                focusNameKey={focusNameKey}
                focusSetupKey={focusSetupKey}
                onEditFunction={() => {setEditorScenario(null);setFunctionEditor(true);}}
                onEditWeights={editWeights}
              />}
              {treePresentation.mode === "canvas" && coverage && <CoverageMatrix index={coverage} selected={coverageCell}
                onSelect={selectCoverage} onOpen={openCoverage} onCriterion={setupCriterion} onAlternative={openCoverageAlternative}
                onIssue={goToIssue} focusKey={coverageFocusKey} />}
            </div>
          )}
          {openTab === "alternatives" && <AlternativesPanel project={project} busy={busy} apply={apply} focusAlternative={alternativeFocus} />}
          {openTab === "measurements" && <>
            <MeasurementsPanel
              project={project}
              validation={validation}
              busy={busy}
              apply={apply}
              focusCell={focusCell}
              coverage={coverage ?? undefined}
              onGoToCriterion={(id) => {
                setSelectedId(id);
                setTab("model");
              }}
            />
          </>}
          <div hidden={tab !== "measurements"}><DerivedMeasurementsPanel project={project} fingerprint={context.fingerprint}
            onDirty={calculationDirtyChanged} onApply={applyCalculated} busy={busy} configuration={context.configuration} onComparison={setModelComparison}/></div>
          {openTab === "weights" && (
            <WeightsPanel project={project} context={context} validation={validation} busy={busy} apply={apply} manage={manageProfile}
              onSelectProfile={(profileId) => store.selectAnalysis({ profileId })} onSelectCriterion={setSelectedId} focusGroup={weightsFocus}/>
          )}
          {openTab === "scenarios" && <ScenarioPanel project={project} context={context} busy={busy} manage={manageScenario}
            onSelect={scenarioId=>store.selectAnalysis({scenarioId})} onEdit={criterionId=>{setSelectedId(criterionId);setEditorScenario(context.scenarioId);setFunctionEditor(true);}}/>}
          {draftTab("classes", <ClassesPanel project={project} context={context} busy={busy} apply={apply} onUnapplied={onUnapplied.classes}/>)}
          {openTab === "judgement" && <ElicitationPanel project={project} context={context} busy={busy} apply={apply}/>}
          {draftTab("uncertainty", <UncertaintyPanel project={project} context={context} busy={busy} apply={apply} onUnapplied={onUnapplied.uncertainty}/>)}
          {draftTab("outranking", <OutrankingPanel project={project} context={context} busy={busy} apply={apply} onUnapplied={onUnapplied.outranking}/>)}
          {draftTab("pairwise", <PairwisePanel project={project} context={context} busy={busy} apply={apply} onUnapplied={onUnapplied.pairwise}/>)}
          {draftTab("requirements", <RequirementsPanel project={project} busy={busy} apply={apply} onUnapplied={onUnapplied.requirements}/>)}
          {evidenceWorkspace}
          <DecisionRecordPanel project={project} fingerprint={context.fingerprint} active={tab === "decision"} wanted={view === "read" ? place?.page === "decision" : tab === "decision"} methods={meta?.methods}
            onDirty={decisionDirtyChanged} onRecorded={setRecorded}/>
          {openTab === "questions" && <QuestionsPanel project={project} context={context} onOpenTab={setTab} workspaceDossier={evidenceDossier} workspaceProposals={proposalWorkspace} workspaceModels={modelComparison} workspaceProxy={proxyInputs}/>}
          {openTab === "sensitivity" && !trial.active && about && rated && <ChangeNote key={`${about} ${rated}`} project={project} context={context} dossier={evidenceDossier}
            companyId={about} criterionId={rated} onProbe={weight => setSensitivityDestination({ criterionId: rated, weight, context, key: ++sensitivitySequence.current })}/>}
          {openTab === "sensitivity" && (trial.active ? <p>{RESET_TRIAL}</p> : <ScopedAnalysis project={project} context={context}>{report =>
            <SensitivityPanel project={project} context={context} validation={report} onSelectCriterion={id => { setSensitivityDestination(null); setSelectedId(id); }} initialProbe={sensitivityDestination}/>}</ScopedAnalysis>)}
          {openTab === "results" && <ScopedAnalysis project={project} context={context}>{report =>
            <ResultsPanel weightTrial={trial} downloadText={downloadText} onExploreMavt={() => store.selectAnalysis({ method: project.sorting ? "mavt_sorting" : "mavt", parameters: null })} onOpenTab={setTab} project={project} context={context} validation={report} onSelectCriterion={setSelectedId} methods={meta?.methods} workspaceDossier={evidenceDossier} studyEvidence={studyEvidence} onParameters={parameters => store.selectAnalysis({ parameters })}/>}</ScopedAnalysis>}
          {openTab === "compare" && <ComparePanel project={project} context={context} onOpenTab={setTab}/>}
          {openTab === "references" && <ReferenceCasesPanel project={project} context={context}/>}
          {/* Kept mounted while hidden so an open proxy declaration survives leaving the tab. */}
          <section className="advanced" aria-label="Advanced comparison" hidden={tab !== "compare"}>
            <h2>Advanced</h2>
            <details><summary>Optional disclosed model proxy</summary>
              <ProxyCriterionPanel project={project} context={context} onDirty={proxyDirtyChanged} onInputs={setProxyInputs}/>
            </details>
          </section>
        </div>
        </main>
      </div>

      {functionEditor && selectedNode?.scale && (selectedNode.value_function || project.scenarios.find(s=>s.id===context.scenarioId)?.value_function_overrides[selectedNode.id]) && meta && <ValueFunctionEditor
        project={project} context={context} node={selectedNode} meta={meta} apply={apply} targetScenarioId={editorScenario}
        onClose={() => setFunctionEditor(false)} onGuard={onCandidateGuard}/>}
      {state.conflict && (
        <ConfirmDialog
          title="This project was changed elsewhere"
          message={`The stored project is no longer the version you started from (it was saved by another window or program). Saving now would overwrite that work, so nothing was written.${notApplied && ` A copy cannot hold what is not applied yet: ${notApplied}.`}`}
          confirmLabel="Reload and discard my changes"
          cancelLabel="Keep editing"
          onCancel={() => store.dismissConflict()}
          onConfirm={() => void store.reload()}
          extra={
            <button
              type="button"
              onClick={() => {
                const first = unappliedRef.current[0]; // the copy would lack it
                if (first) { store.dismissConflict(); setTab(first); return; }
                void store.saveCopy().then((id) => {
                  if (id) {
                    store.dismissConflict();
                    setLeaveGuard(null);
                    onOpenOther(id);
                  }
                });
              }}
            >
              {notApplied ? `Apply or cancel ${notApplied} first` : "Save mine as a separate copy"}
            </button>
          }
        />
      )}
    </div>
    </>}/>
    </CompanyExplorer>
    </WeightTrialGate>
    </EditorViewContext>
  );
}
