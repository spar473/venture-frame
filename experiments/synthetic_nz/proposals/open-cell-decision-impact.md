Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Proposal: open-cell decision impact

**Decision to support.** Which missing rating is most worth resolving before a
screen? Rank open cells by the fraction of permitted one-cell ratings that changes
the leader set or the target alternative's class, under explicitly stated assumptions.

**Exact reuse.** Start from
`mcda_studio.services.decision_impact_service.decision_impact`. Its trial loop already
uses `mcda_studio.methods.mavt.value_functions.build_evaluator`,
`mcda_studio.methods.mavt.aggregation.overall_values` and `rank_values`, and
`mcda_studio.methods.sorting.classes.class_index` with existing boundaries. Keep
those functions and their existing tie semantics; do not recreate scoring in a UI.

**Work still needed.** The current function calls `prepare_mavt`, rejects incomplete
models, and trials entered labelled cells only. It cannot simply be called on these
open panels. A future implementation needs an explicit completion/uncertainty policy
for the other open cells before a leader is defined. Keep hypothetical completions
in memory, never save them as measurements. For each supported ordinal cell, enumerate
its permitted labels in the agreed reference state and count leader/class changes.
If several reference completions are used, show the resulting range and denominator.
Uniformly counting labels is an assumption, not the chance that a rating is true.
Numeric open cells need an explicitly reviewed domain/range policy; until then show
them as unsupported, rather than silently assigning ordinal rungs or zero. Retain
the existing trial/work caps, and report unavailable cells with reasons.

**Required tests before implementation ships.** A small oracle case where one
missing label flips a tied leader; a fixed-boundary class crossing; several open
cells with different permitted completions; zero-weight and screened-only leaves;
numeric unsupported handling; stable ordering of equal impacts; existing work-limit
refusal; project/dossier bytes and fingerprints unchanged; no proposed rating counted
as accepted. Existing decision-impact and missing-measurement tests must still pass.

**Claim supported.** Conditional one-cell sensitivity can guide the next research
question under the stated reference assumptions. **Claim not supported.** This is
not global robustness, empirical value of information, a probability of success,
a causal ranking of diligence spending, or a remedy for MNAR follow-up. The synthetic
replay alone cannot validate the proposed completion policy. No engine code changed.
