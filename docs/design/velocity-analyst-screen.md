# Velocity analyst screen: decisions and implementation

The owner selected a generalist pre-seed/seed mandate on 4 December 2026 and requested a complete
update and merge. The new [analyst example](../../examples/velocity_100k_winners_analyst_2026/README.md)
replaces the reduced comparison as the primary current case. Historical award-day and first December
builds remain reproducible with their original inputs and report bytes.

## Preferences

The default illustrative swings are Team 25, Problem and solution 30, Market 25, Traction 20.
Technical uses 30/35/15/20; Commercial 20/25/30/25. These exact numbers are analyst proposals under
the selected mandate, not claimed partner elicitation. Team divides expertise/coverage 3:2;
Problem divides need/advantage 1:1; Market divides buyer/economics/opportunity 2:2:1; Traction divides
maturity/external commitment 2:3. Every five-level scale maps to 0/.25/.5/.75/1. Changing anchors
changes the meaning of the swings and requires revisiting preferences.

Why this starting point: Team receives a quarter of the total swing without letting academic
credentials dominate. Problem/solution receives 30% because unmet need and a comparative proposition
are central before revenue exists. Market gives 20 points to buyer access and economics, and only
5 to reachable scale, so a broad headline market cannot dominate. Traction gives 12 points to
external commitment and 8 to maturity, avoiding a simple reward for whichever sector deploys fastest.
The technical variant reduces exposure to unknown economics; its narrower ranges must not be
mistaken for better source reliability. These are defensible starting trade-offs, not estimated
predictors of investment outcomes. More profiles do not create more evidence.

Need assesses the underlying problem; customer commitment assesses the venture's external evidence.
Advantage assesses a comparative proposition or benefit; maturity assesses development state.
A named development partner may inform buyer access and external commitment, which are related:
the latter rewards depth of commitment, the former clarifies who buys. This overlap is disclosed;
a future elicitation should check preferential independence before attaching high weights to both.
Regulatory, IP, cap-table and capital-to-milestone unknowns remain diligence gates in the briefs.
Regulation is not scored again as a generic risk penalty. Sector forecasts are research context.

## Rubric v2 (11 December 2026)

The first analyst rubric used rungs such as "repeat paid uptake" and "scalable margins". Those are
Series A evidence, so all six ventures sat at rungs 1 to 3 and no rung separated them. Rubric v2
keeps the nine criteria and the weights and rewrites the rungs for pre-seed evidence. Rung 5 is now
reachable by a strong pre-seed venture: a founder who has built and scaled a comparable venture, or
repeated live use by hundreds of users. Rung 1 is an observed weak state, never "no information":
cells with no public evidence stay unknown. The owner reviewed every rating against v2 on
11 December, and the ratings were re-sourced where new primary pages were found. Each remaining
unknown has a disclosed judgement rung, used only for a separately labelled judgement reading.

## Unknowns and results

The new screen has nine leaves, 42 sourced draft judgements and 12 explicit unknowns (rubric v2,
11 December 2026: rungs set for pre-seed evidence; before it, 38 and 16). No market
estimate is invented for comparability. Every venture retains every criterion and the full weight
profile. Missing economics and reachable opportunity remain unresolved for all six.

`screening_bounds_service` reuses the existing MAVT evaluator for two temporary endpoint completions.
Only missing qualitative ratings are supported. Numeric unknowns are refused explicitly; local
numeric anchors are never inferred. Non-missing validation errors prevent bounds. The response
contains ranges, entered-weight coverage and strict pairwise order certified over all unknown
completions. It contains no midpoint, probability or substituted ranking. Ratings, weights and the
selected scenario are held fixed; dependence between unknowns is not modelled. A one-rung change to
an entered rating can remove a certified relation. The lower bound is not a pessimistic forecast.

The source project is never changed. The stored project schema, normal evaluator and completed
analysis records are unchanged. An optional response field adds bounds to unavailable screening
summaries. Reports include them only with `include_incomplete_bounds=True`, preserving old report
bytes. The UI requests that option and renders proposed commercial theses and diligence requests
from existing alternative metadata. Claim reviews remain pending; no person is impersonated.

## Verification

Independent arithmetic enumerates complete toy models and checks endpoint ranges, zero weights,
scenario overrides and source immutability. Separate regression arithmetic checks all six generalist
ranges, all cell/source bindings and cutoff rejection. HTTP and browser tests cover all-six display,
profile changes, explicit unknown selection, report parity and no writes while viewing. Existing
historical report and fixture checks remain mandatory. Source research and its remaining access
limits are recorded in the [analyst review](../../cases/5-velocity-100k-winners/december-2026/ANALYST-REVIEW.md).
