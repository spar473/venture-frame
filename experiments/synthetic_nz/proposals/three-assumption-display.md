Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Proposal: three-assumption leader display

**Decision to support.** For one named leader, show its first-place share under
ranking-only, conviction and trade-off-derived weights, then whether it remains a
leader under all three. Keep the same leader identity across the columns; show any
alternative that takes over rather than silently replacing the row's subject.

**Exact reuse.** Reuse
`mcda_studio.services.tradeoff_service.build_prior(..., choice="ranking")` for the
ranking prior and `mcda_studio.services.conviction_prior_service.conviction_prior`
for explicitly stated conviction draws. For actual, reviewed person answers, reuse
`mcda_studio.services.tradeoff_service.fit` and `weight_samples`. Evaluate each
through `mcda_studio.services.analysis_service.evaluate_project` with the existing
SMAA-2 samples path, `mcda_studio.methods.smaa.samples.supplied`, pinning its digest.
`mcda_studio.services.elicitation_service.elicitation_preview` already provides a
read-only pattern for comparing stated/ranking/conviction assumptions; build on it.

**Work still needed.** Assemble a read-only comparison that holds the project,
measurement uncertainty, profile, cutoff, sample count and confidence level fixed.
Display each prior's basis, recorded conviction, answer provenance, diagnostics,
first-place and sole/tied-first shares, and the engine's intervals. Define survival
as membership of the maximum first-place-share leader set in every available column;
handle ties explicitly. If a branch lacks a stated conviction, usable person-answer
fit or complete measurements, show unavailable and leave all-three survival unknown.
Do not select a conviction to make a leader survive. Shared measurements and common
random draws make columns dependent; they are sensitivity scenarios, not replications.

**Required tests.** Same inputs and seed reproduce results; leading identity remains
fixed across columns; tied leaders; disagreement between priors; missing conviction;
fingerprint/digest mismatch; missing measurements; rejected or nonconverged fits;
project bytes unchanged. Preserve `weight_samples`' existing refusal to turn simulated
answers into usable weights. Synthetic diagnostic draws must remain labelled diagnostic,
never relabelled as person-reviewed answers to make this display run.

**Claim supported.** The named leader's standing is stable or sensitive across these
three stated preference assumptions. **Claim not supported.** Its share is not a
venture's chance of success; survival is not robustness to missing evidence, selection
bias or all possible preferences. This note implements no engine changes and does
not claim the sparse replay can currently populate all three columns.
