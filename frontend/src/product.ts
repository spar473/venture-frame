/**
 * Product configuration: the name, wording and display settings of Venture Frame, built on the
 * domain-neutral `mcda_studio` engine. Wording only; nothing here enters a calculation or an export.
 */

export const PRODUCT_NAME = "Venture Frame";

export const PRODUCT_TAGLINE = "Decision support for early-stage venture screening";

/** Starter ids shown as cards on the start page, in this order. Every starter stays available in
 * New project… → Starter gallery. */
export const START_PAGE_STARTERS: readonly string[] = ["blank", "venture_screening_study", "venture_screening"];

/** Bundled examples shown as start-page cards after the starters, in this order. Each one opens in
 * Analyst view on Results, because it is a finished screen to read rather than a model to build.
 * Every example stays available in Projects → Examples…. */
export const START_PAGE_EXAMPLES: readonly { name: string; title: string; tagline: string }[] = [
  { name: "velocity_100k_winners_analyst_2026", title: "Pre-seed screening: Velocity winners", tagline: "Six award winners, unknown ratings shown as ranges" },
];

/** Examples that open in Analyst view on Results when added, from the start page or Examples…. */
export const ANALYST_FIRST_EXAMPLES: readonly string[] = START_PAGE_EXAMPLES.map((example) => example.name);

/** Decimal places for values, margins and contributions in the Analyst view only. */
export const ANALYST_DECIMALS = 3;
