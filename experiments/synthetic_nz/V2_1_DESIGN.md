Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# V2.1 design, registered before generation

Base f87c152; review read first: ~/synthetic-nz-out/v2/review-claude-REVIEW.md.
N1/N2/N3/P1 approved by Kevin 2026-12-06. No push, PR, merge, engine/schema/shared-fixture edits or graph refresh. Repository changes stay in experiments/synthetic_nz and the authorized boundary test. External writes are limited to the explicitly requested synthetic-nz-out artifacts, reference clone and synthetic-nz venv. Preserve all v1/v2 artifacts and historical REPORT text. New outputs: ~/synthetic-nz-out/v2.1/.

## Frozen closure mechanism

Replace v2's single hiding probability by base hiding rate .78 and quiet multiplier
(.78+.12)/.78 = 15/13. Both are inherited from v1's unknown_closed=.78 and
unknown_quiet_extra=.12; they reproduce v1's .78/.90 closure-dependent follow-up
probabilities as ONE hiding mechanism, rather than stacking v1's reporting and
follow-up losses. For venture i, p_i=min(1, base * multiplier**quiet_i).
The existing independently appended closure uniform determines hiding once.
No second follow-up loss applies to a closure. Administrative reporting lag remains.
This is an assumption, not an empirical estimate; no recovery is used to select it.
No calibration is planned: all other v2 parameters and calibrated grids stay frozen.
If the quiet-closure realism check fails, report failure without changing these values.
Main demonstration must retain at least 30 visible closure endpoint events; otherwise
report the failure and stop Gate 1.

Keep five sweep levels [.1,.3,.5,.7,.9], shared oracle cohort, events, exposure,
root/recovery seeds and uniforms. At each level compare heterogeneous hiding to a
homogeneous control hiding EXACTLY the same number of closure events (lowest
uniforms). This isolates who is hidden at fixed amount, with quiet/nonquiet hiding
counts and slope/intercept distortions printed. A single seed is a sensitivity
demonstration, not a general Monte Carlo bias claim; nonmonotone and small effects
are retained. Do not choose levels or parameters from fits.

## Unchanged analysis and gates

Keep two held-out realism targets excluded from choices, and score them only after
48 choice fits, 40 DD11/control runs and six hazard fits. Repeat all eight original
power cohorts before recovery; funding/closure power >=.80 each, exit weak by design.
Keep all original choice bars, convergence thresholds, seeds, DD11 questions/prior,
sampler settings and realism bands. Two full builds must match bytes; earlier tests
must pass with only external test destinations redirected to avoid v1/v2 writes.
Quiet realism pass is not a Gate 1 condition, honest reporting is.

Each block commits and updates the external handoff before its GATE-n.md. Stop at
any failed gate. Block 2 adds approved Parquet/<=200 venture fixture and reference
refresh/name audit; deciders already exist and remain schema/FK checked. Block 3
uses existing project/dossier formats only for 2022 H1; missing ratings remain open,
never zero or fabricated. If existing semantic validation cannot accept them, report
that Gate 3 fails and do not proceed to Block 4.

Block 4 defaults (only after Gates 1-3): gates 2020-07-01, 2022-07-01,
2025-07-01; Technical/IP-led ranking weights, existing SMAA-2 defaults and fixed
recovery seed. Top pick count equals each decider's actual advance count for a fair
capacity comparison. Use deterministic 2,000 venture bootstrap replicates with
recovery_seed for agreement and Spearman intervals; undefined statistics stay null.
Use public reported-before-gate evidence only. Later public outcomes are selection
biased; oracle outcomes, if printed as a diagnostic, must be separately labelled.
No tuning to agreement. Proposal notes name existing functions and required tests,
with no engine implementation.


## Dated post-result deviation: Gate 3, Kevin approval 2026-12-06

The original strict-completeness Gate 3 failed at 4e24a9a, after reporting 13,733
missing-measurement errors. Kevin then approved replacing the defective gate with
the four conditions in GATE3_AMENDMENT_2026-12-06.md. This amendment was made
AFTER seeing the result. Preserve the original failure; do not call the amendment
preregistered. Full semantic completeness continues to fail, even if the amended
loader gate passes. Check all four conditions before proceeding to approved Block 4.
No test, bar, tolerance, seed, engine, schema, or generated panel changes.
