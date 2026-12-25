/**
 * Product configuration for Read, the plain first layer: Venture Frame's words for a class, a
 * must-have, a company, a rating and a question. Wording only: nothing here enters a calculation,
 * a saved file, a report or a memo, and every lookup falls back to the project's own names.
 */
import type { EvidenceTag } from "./api/types";

interface ProjectWords {
  /** What a company here is chosen for. Without it, the Decision page says only that it was chosen. */
  chosenFor?: string;
  /** A short name for lists and charts, and one line on what the company does. */
  companies: Readonly<Record<string, { name?: string; about: string }>>;
  /** A rating's short name, and the question a person would ask about it. */
  ratings: Readonly<Record<string, { name: string; question: string }>>;
  /** Why a company misses a must-have, by requirement. */
  mustHaves: Readonly<Record<string, string>>;
  partners: Readonly<Record<string, string>>;
}

const NZ_SCREENING: ProjectWords = {
  chosenFor: "due diligence",
  companies: {
    captivate: { name: "Captivate", about: "Captures carbon dioxide from industrial gases." },
    wellumio: { about: "A portable MRI scanner for the brain." },
    scentian_bio: { about: "An electronic nose for checking food quality." },
    hectre: { about: "Fruit imaging and orchard software." },
    wych: { about: "Open banking connections between banks and apps." },
    upstock: { about: "Ordering software for foodservice suppliers and the venues they sell to." },
    kea_aerospace: { about: "Solar-powered aircraft for the stratosphere." },
    hnry: { about: "Accounting and tax for sole traders." },
  },
  ratings: {
    founder_problem_fit: { name: "Knows the problem", question: "How long have the founders worked in this field?" },
    team_completeness: { name: "Covers the key roles", question: "Who builds, who sells, and are they full time?" },
    track_record: { name: "Track record", question: "What have the founders built or run before?" },
    board_advisors: { name: "Board and advisers", question: "Who on the board knows this sector?" },
    problem_severity: { name: "Need for it", question: "How badly do customers need this?" },
    defensibility: { name: "Hard to copy", question: "What stops a rival copying it?" },
    readiness: { name: "Ready to use", question: "What can customers use today?" },
    regulatory_burden: { name: "Rules to clear", question: "Which approvals does it still need?" },
    market_size: { name: "Market size", question: "How big is the market it can really sell into?" },
    market_growth: { name: "Market growth", question: "Is its market still growing that fast?" },
    competitive_intensity: { name: "Competition", question: "Who else sells this, and how well funded are they?" },
    route_to_market: { name: "Path abroad", question: "How will it sell outside New Zealand?" },
    customer_validation: { name: "Customers", question: "Who pays for it today?" },
    commercial_stage: { name: "Sales stage", question: "How much does it sell, and is that growing?" },
    partnerships: { name: "Partnerships", question: "What have its partners signed?" },
    milestone_delivery: { name: "Delivers on plan", question: "Did it deliver what it last promised, on time?" },
    hq_country: { name: "Head office", question: "Is its head office still in New Zealand?" },
    stage: { name: "Funding stage", question: "What was its last funding round?" },
    sector: { name: "Sector", question: "Which sector is it really in?" },
  },
  mustHaves: {
    hq_in_nz: "its head office is outside New Zealand",
    stage_at_most_series_a: "past this fund's stage limit",
    sector_in_fund_list: "outside this fund's sectors",
  },
  partners: { technical_ip: "Technical partner", commercial_traction: "Commercial partner" },
};

const VELOCITY: ProjectWords = {
  chosenFor: "due diligence",
  companies: {
    "ivf-decision-support-tool": { name: "IVF support tool", about: "Helps IVF clinics choose between embryos." },
    "deployable-space-optics": { name: "Space optics", about: "Fold-out light shields for cameras on satellites." },
    pollsport: { name: "NextPlay", about: "A free live-prediction game for sports crowds, paid for by sponsors." },
    scentsation: { about: "Scents released beside a product display in a shop." },
    tango: { about: "A wearable that lets a partner signal a snorer to move." },
    "automated-breast-mri-reporting": { name: "Breast MRI reports", about: "Software that measures and reports breast MRI scans." },
  },
  ratings: {
    expertise: { name: "Knows the field", question: "What has the team done in this field before?" },
    coverage: { name: "Covers the key roles", question: "Which key roles are still empty?" },
    need: { name: "Need for it", question: "Who, outside the team, says this is a problem?" },
    advantage: { name: "Better than rivals", question: "Why choose this over what people use now?" },
    buyer: { name: "Buyer", question: "Who pays, and how will the team reach them?" },
    economics: { name: "Money per sale", question: "What does one sale cost, and what does it earn?" },
    opportunity: { name: "Reachable market", question: "How many customers could really buy it?" },
    maturity: { name: "How far it works", question: "What works today outside the lab?" },
    validation: { name: "Customer commitment", question: "Who has signed or paid so far?" },
  },
  mustHaves: {},
  partners: { generalist: "Generalist partner", technical: "Technical partner", commercial: "Commercial partner" },
};

/** By project id. A separate copy has its own id, so it reads in the project's own names. */
const WORDS: Readonly<Record<string, ProjectWords>> = {
  nz_venture_screening_study: NZ_SCREENING,
  nz_venture_screening_claims_shaken: NZ_SCREENING,
  nz_venture_screening_claims_haircut: NZ_SCREENING,
  velocity_100k_winners_analyst_2026: VELOCITY,
};

const NO_WORDS: ProjectWords = { companies: {}, ratings: {}, mustHaves: {}, partners: {} };
export const wordsFor = (projectId: string): ProjectWords => WORDS[projectId] ?? NO_WORDS;

/** Plain class names, by class id. Saved files, reports and memos keep the project's own. */
export const CLASS_TEXT: Readonly<Record<string, string>> = { prioritise_for_diligence: "Look first" };

/** Said on the Decision page when the record shown came with an example. */
export const EXAMPLE_DECISION_NOTE = "An illustration, not a real decision or investment advice.";

/** What a rating rests on, in a reader's words. The tag itself is derived in Python. */
export const READ_TAG_TEXT: Readonly<Record<EvidenceTag, string>> = {
  independent: "Independent source",
  self_reported: "Company says so",
  judgement: "Judgement",
  unreviewed: "Not reviewed yet",
  differs: "Evidence disagrees",
  unknown: "Unknown",
};

/** Bundled examples that are one case read under different assumptions about its claims. The first
 * is the case itself. Each runs through the ordinary re-run service: nothing is combined here. */
export const CASE_READINGS: Readonly<Record<string, readonly { example: string; name: string; when: string; moves: string }[]>> = {
  nz_venture_screening_study: [
    { example: "nz_venture_screening", name: "As rated", when: "if judgement ratings, market figures and weights shift a little",
      moves: "Judgement ratings, market figures and weights shift a little" },
    { example: "nz_venture_screening_claims_shaken", name: "Claims shaken", when: "if company claims and older sources could also be one level out",
      moves: "Company claims and outdated sources can also be a level higher or lower" },
    { example: "nz_venture_screening_claims_haircut", name: "Claims marked down", when: "if every one of those claims and sources is one level too kind",
      moves: "Every one of those claims and sources is set a level lower" },
  ],
};

/** The other readings of a case are not cases of their own, so Examples… folds them away. */
export const READING_EXAMPLES: readonly string[] = Object.values(CASE_READINGS).flatMap(readings => readings.slice(1).map(r => r.example));
