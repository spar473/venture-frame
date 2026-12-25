/**
 * Product configuration: the name, wording and display settings of Venture Frame, built on the
 * domain-neutral `mcda_studio` engine. Wording only; nothing here enters a calculation or an export.
 */

export const PRODUCT_NAME = "Venture Frame";

export const PRODUCT_TAGLINE = "Decision support for early-stage venture screening";

/** The layers of a project. Read says what to do; Workings shows why; Edit is where the model changes. */
export const LAYER_NAMES = { read: "Read", analyst: "Workings", builder: "Edit" } as const;

/** Starter ids shown as cards on the start page, after the examples, in this order. Every starter
 * stays available in New project… → Starter gallery. */
export const START_PAGE_STARTERS: readonly string[] = ["blank"];

/** Starters listed in Examples… as well, because they are worked examples more than starting points. */
export const EXAMPLES_WINDOW_STARTERS: readonly string[] = ["venture_screening"];

/** Bundled examples shown as the first start-page cards, in this order. Each one opens in
 * Read, because it is a finished screen to read rather than a model to build.
 * Every example stays available in Projects → Examples…. */
export const START_PAGE_EXAMPLES: readonly { name: string; title: string; tagline: string }[] = [
  { name: "nz_venture_screening", title: "Venture screening", tagline: "Eight real NZ startups, public information" },
  { name: "velocity_100k_winners_analyst_2026", title: "Pre-seed screening: Velocity winners", tagline: "Six award winners, unknown ratings shown as ranges" },
];

/** Examples that open in Read when added, from the start page or Examples…. */
export const READ_FIRST_EXAMPLES: readonly string[] = START_PAGE_EXAMPLES.map((example) => example.name);

/** Bundled projects, by id, that screen real companies: project lists count "companies" there, and the
 * Decision page says what one was chosen for. Any other project, a copy with an id of its own included,
 * may compare anything, so it keeps the general words. */
export const VENTURE_CASES: readonly string[] = [
  "nz_venture_screening_study",
  "nz_venture_screening_claims_haircut",
  "nz_venture_screening_claims_shaken",
  "nz_deeptech_vc_study",
  "nz_first_round_retrospective",
  "velocity_100k_winners_analyst_2026",
  "velocity_100k_winners",
  "velocity_100k_winners_evidence_only",
  "velocity_100k_winners_december_2026",
  "velocity_100k_winners_december_2026_all_winners",
];

/** What a company in a venture case is chosen for: the next step, never an investment. */
export const VENTURE_CHOSEN_FOR = "due diligence";

/** Earlier snapshots of a case, kept for the record. Examples… folds them under "Historical
 * snapshots" so the current assessment is the one a visitor sees first; each stays addable. */
export const HISTORICAL_EXAMPLES: readonly string[] = [
  "velocity_100k_winners",
  "velocity_100k_winners_evidence_only",
  "velocity_100k_winners_december_2026",
  "velocity_100k_winners_december_2026_all_winners",
];

/** Wording for the engine's evidence tags. The tag itself is derived in Python. "Independent
 * source" names the kind of source a person reviewed, not an independent fact-check. */
export const EVIDENCE_TAG_TEXT: Readonly<Record<"independent" | "self_reported" | "judgement" | "unreviewed" | "differs" | "unknown", { label: string; help: string; tone: string }>> = {
  independent: { label: "Independent source", help: "From a source independent of the company; a person reviewed the claim. Not an independent fact-check.", tone: "verified" },
  self_reported: { label: "Company-reported", help: "The company's own claim; a person reviewed it.", tone: "warn" },
  judgement: { label: "Judgement", help: "A reviewed rating that rests on the rater's judgement; no source settles it.", tone: "option" },
  unreviewed: { label: "Unreviewed draft", help: "At least one claim here has not been reviewed by a person yet, or no claim is attached.", tone: "bad" },
  differs: { label: "Differs from review", help: "A person reviewed the evidence for this rating and settled on another value.", tone: "bad" },
  unknown: { label: "Unknown", help: "No rating yet: an open question, not a low score.", tone: "unknown" },
};

/** Venture Frame's words for the engine's alternative brief: the screening memo. Kept equal to
 * cases/memos/wording.json, which builds the committed showcase memos (a test checks). */
export const MEMO_WORDING: Readonly<{ title: string; framing: string; not_assessed: string[]; tag_labels: Record<string, string> }> = {
  title: "Screening memo",
  framing: "A screening memo written before any term sheet, from public information. It is not investment advice.",
  not_assessed: [
    "Financials, burn, runway and use of funds",
    "Round size, valuation, cap table and terms",
    "Outcome scenarios, exit paths and return potential",
    "Portfolio fit, check size and reserves",
  ],
  tag_labels: { self_reported: "Company-reported" },
};
