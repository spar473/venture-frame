Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Proposal: decision-focused trade-off questions

**Decision to support.** Ask the preference question expected to change the current
first-place-share vector most, and stop when that vector settles. This targets the
screening decision rather than simply reducing uncertainty about every weight.

**Exact reuse.** Reuse
`mcda_studio.services.tradeoff_service.context` and `candidates` for existing
value-function contrasts; `mcda_studio.methods.tradeoff.answer_probabilities` and
`first_probabilities` for the current draws; and the existing `SmcState.add` path
for an answer actually supplied. Reuse `mcda_studio.methods.tradeoff.should_stop`.
The current `tradeoff_service.next_question` calls `select_question`, which chooses
the answer split closest to 50/50. It does not already optimize first-place impact.

**Proposed lookahead.** For each unasked, non-implied candidate, partition current
particles by its two possible answers without mutating the live state. Compute the
first-place-share vector in each partition. Score the question by the answer-
probability-weighted L1 movement from the current vector; use a fixed candidate-
order tie break. Label this finite-particle lookahead approximate: masks are not a
new rejuvenated SMC fit, and a low-probability answer can have few particles. After
a person's answer, run the existing actual-update/consistency path. Keep conflicts,
skips and answer provenance. Keep the existing stop window, 99% sampling-noise
criterion and maximum-question cap; do not tune them from the synthetic replay.
Missing model inputs still block context construction; no midpoint ratings are invented.

**Required tests.** An oracle where a nearly 50/50 question leaves first place
unchanged but an unequal split changes it; ties and deterministic candidate order;
implied and already-asked questions excluded; empty/small partitions; contradictory
and skipped answers; live SMC state/RNG unchanged by lookahead; actual answers still
use existing constraints; existing stopping/cap tests unchanged. Compare calibration
of the lookahead estimate across fixed seeds before claiming efficiency gains.

**Claim supported.** Under the stated model and current draws, a selected question
has high estimated impact on first-place shares, and later changes are small relative
to the existing stopping criterion. **Claim not supported.** Stopping does not prove
correct weights, an optimal venture choice, global robustness, fewer real interviews,
or passing DD11's half-error-by-15 bar. The existing DD11 failures are not fixed by
this proposal. No selector, engine function, test, bar or seed was changed here.
