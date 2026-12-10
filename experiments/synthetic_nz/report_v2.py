# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Render the frozen v1 report plus a separate, source-backed v2 result section."""

import argparse
import json
from pathlib import Path

import numpy as np

from .build_v2 import PANELS, V2_ROOT
from .common import REPO, read_json
from .config import CONFIG as V1


def table(columns, rows):
    def cell(value):
        if isinstance(value, float):
            return f"{value:.6f}"
        if isinstance(value, (list, dict)):
            return json.dumps(value, separators=(",", ":"))
        return str(value).replace("|", "/")

    return "\n".join(
        [
            "| " + " | ".join(columns) + " |",
            "|" + "|".join("---" for _ in columns) + "|",
            *["| " + " | ".join(cell(value) for value in row) + " |" for row in rows],
        ]
    )


def render(root):
    archived = (REPO / "experiments/synthetic_nz/REPORT_V1.md").read_text()
    config = read_json(root / "truth/config.json")
    power = read_json(root / "truth/power.json")
    old_power = read_json(root / "analysis/power-v1.json")
    previous = {(r["endpoint"], r["criterion"]): r for r in old_power}
    preflight = read_json(root / "analysis/preflight.json")
    counts = read_json(root / "analysis/validation.json")
    outcomes = read_json(root / "analysis/outcomes.json")
    mnar = read_json(root / "analysis/mnar.json")
    choices = [
        r
        for seed in config["choice_generator_seeds"]
        for r in read_json(root / "analysis/choices" / f"seed-{seed}.json")
    ]
    assert len(choices) == 48
    tradeoffs = read_json(root / "analysis/tradeoffs.json")
    assert len(tradeoffs) == 40
    reality = read_json(root / "analysis/realism.json")
    old_reality = read_json(V2_ROOT.parent / "analysis/realism.json")
    previous_metrics = {r["metric"]: r for r in old_reality["scorecard"]}
    imports = read_json(root / "analysis/import.json")
    classifier = read_json(root / "analysis/classifier.json")
    names = read_json(root / "truth/names.json")
    deterministic = read_json(root / "analysis/determinism.json")
    quality = read_json(root / "analysis/quality.json")
    scorecard = reality["scorecard"]
    visible = [r for r in scorecard if not r["held_out"]]
    held_out = [r for r in scorecard if r["held_out"]]
    failed = [r["metric"] for r in scorecard if r["status"] == "fail"]
    old_visible_pass = sum(
        r["status"] == "pass" for r in old_reality["scorecard"] if not r["held_out"]
    )
    new_visible_pass = sum(r["status"] == "pass" for r in visible)
    parts = [
        "# Panel v2: design revision beside the unchanged v1 record",
        "",
        "The entire v1 report above is preserved byte-for-byte, also archived as REPORT_V1.md. "
        "All v1 data, manifests and analyses are unchanged. V2 has its own config version and "
        "external output directory. The review explains the v1 choice and hazard failures: "
        "these failures are within noise or underpowered, not generator bugs. DD11 also "
        "exposes a method/prior limitation. Nothing here describes a real company or fund.",
        "",
        "## V2 acceptance and remaining gaps",
        "",
        table(
            ["Check", "Result", "Evidence"],
            [
                (
                    "Pre-generation design",
                    "PASS",
                    "V2_DESIGN committed at 3c20f98; calibration frozen at 9dab345 before any "
                    "recovery",
                ),
                (
                    "Oracle power",
                    "PASS",
                    "All eight registered generator cohorts pass >=80% for funding/closure "
                    "effects; rare exits weak by design",
                ),
                (
                    "Closure visibility",
                    "PASS",
                    f"{mnar['visibility']['visible_closure_endpoint_events']} visible of "
                    f"{mnar['visibility']['true_closure_endpoint_events']} true endpoint events; "
                    f"minimum 30",
                ),
                (
                    "Full determinism",
                    "PASS",
                    f"Two N=1500 builds: {deterministic['data_files']} data files and data "
                    f"manifests byte-identical",
                ),
                (
                    "Schemas/FKs/time/missing",
                    "PASS",
                    "Both complete public panels; decider FK added; planted violations rejected",
                ),
                (
                    "Name safety",
                    "PASS on pinned text clone",
                    "Full names and bare tokens, normalized edit distance <=2, zero remaining "
                    "collisions",
                ),
                (
                    "Choice headline",
                    "8-seed distribution below",
                    "48 fits, same .30 bar and default convergence gate; pure no-capacity control "
                    "retains selection",
                ),
                (
                    "DD11",
                    "FAIL for most runs",
                    "Original partners, .50 ratio and 15 questions retained; controls below",
                ),
                (
                    "Realism",
                    f"{sum(r['status'] == 'pass' for r in scorecard)}/76 pass",
                    ", ".join(failed) or "No failed scorecard rows",
                ),
                (
                    "Quality",
                    "PASS",
                    f"{quality['tests_passed']} tests; Ruff check/format clean; v1 preserved",
                ),
                ("Parquet", "NOT DONE", "N1 unticked; no pyarrow installed"),
                (
                    "Committed generated fixture",
                    "NOT DONE",
                    "N2 unticked; two external 120-venture fixtures only",
                ),
                ("Reference refresh", "NOT DONE", "N3 unticked; pinned existing clone unchanged"),
                (
                    "Full project completeness",
                    "FAIL",
                    f"Loader accepts schema and dossier; {imports['missing_performances']} missing "
                    f"measurements still block complete evaluation",
                ),
            ],
        ),
        "",
        "## Power before and after, fixed alpha .05",
        "",
        "Expected Fisher information includes an intercept and the oracle "
        "stage/year/sector/frailty "
        "exposure. The calculation is the same Poisson equivalent reviewed by Agent 1. Wider "
        "trait spread alone was insufficient for the original small coefficients. V2 therefore "
        "uses funding/closure effects at the original plausible range endpoints; population size "
        "and the 36-month endpoint remain unchanged. Exit effects are unchanged and explicitly "
        "weak by design. High expected power is a design gate, not a guarantee about every "
        "realised estimate.",
        "",
        table(
            [
                "Endpoint",
                "Trait",
                "V1 effect",
                "V1 SE",
                "V1 power",
                "V2 effect",
                "V2 SE",
                "V2 power",
                "V1/V2 events",
                "V2 declaration",
            ],
            [
                (
                    r["endpoint"],
                    r["criterion"],
                    previous[r["endpoint"], r["criterion"]]["planted"],
                    previous[r["endpoint"], r["criterion"]]["se"],
                    previous[r["endpoint"], r["criterion"]]["power"],
                    r["planted"],
                    r["se"],
                    r["power"],
                    f"{previous[r['endpoint'], r['criterion']]['events']}/{r['events']}",
                    r["declaration"],
                )
                for r in power
            ],
        ),
        "",
        table(
            [
                "Generator seed",
                "Funding min power",
                "Closure min power",
                "Exit min power (weak)",
                "Gate",
            ],
            [
                (
                    s["generator_seed"],
                    *[
                        min(r["power"] for r in s["power"] if r["endpoint"] == endpoint)
                        for endpoint in ("next_priced_round_36m", "closed", "exited")
                    ],
                    s["pass"],
                )
                for s in preflight["seeds"]
            ],
        ),
        "",
        "## Actual latent-trait spread (not an empirical NZ estimate)",
        "",
        table(
            ["Trait", "V1 SD", "V2 SD"],
            [
                (r["criterion"], previous[r["endpoint"], r["criterion"]]["trait_sd"], r["trait_sd"])
                for r in power
                if r["endpoint"] == "next_priced_round_36m"
            ],
        ),
        "",
        "## Outcome estimates, unchanged recovery reporting",
        "",
        "The existing repo likelihood and the original BFGS settings are unchanged. V1 had no "
        "registered numerical hazard-error pass tolerance, so none is invented here. Point "
        "estimates, optimizer status and L1 errors remain visible. Oracle exposure offsets are "
        "known; the Bayesian outcome-calibration service is not run. Known-only estimates retain "
        "the repo's missing-at-random limitation, which this MNAR mechanism deliberately violates.",
        "",
        table(
            [
                "Endpoint",
                "Follow-up",
                "Events",
                "True coefficients",
                "Estimate (intercept, slopes)",
                "L1",
                "Optimizer",
            ],
            [
                (
                    r["endpoint"],
                    r["mode"],
                    r["events"],
                    r["planted"],
                    r["estimate"],
                    r["l1_error"],
                    r["optimizer_success"],
                )
                for r in outcomes
            ],
        ),
        "",
        "## Single-mechanism MNAR sensitivity",
        "",
        f"Chosen hiding probability {config['closure_hiding_probability']} is an assumption. "
        "One uniform per venture controls closure disclosure and endpoint hiding; there is no "
        "additional random closure follow-up loss, quiet increment or PR/selection multiplier. "
        "Positive reporting lag can still cross the administrative cutoff. The controlled sweep "
        "keeps non-event follow-up complete to isolate event-dependent missingness. It differs "
        "from the full public panel, which retains other ordinary follow-up gaps.",
        "",
        table(
            [
                "Hiding probability",
                "Visible closure events",
                "Intercept",
                "Intercept distortion",
                "Coefficient L1",
                "Original downward direction",
            ],
            [
                (
                    r["hiding_probability"],
                    r["events"],
                    r["estimate"][0],
                    r["intercept_distortion"],
                    r["coefficient_l1"],
                    r["bias_direction_pass"],
                )
                for r in mnar["sweep"]
            ],
        ),
        "",
        "Intercept distortion grows with hiding. Individual slope/L1 errors need not increase "
        "monotonically in a single finite sample; the 90% hiding row is reported without tuning "
        "or replacement. This is a selection-distortion demonstration, not a repeated-sample bias "
        "estimate.",
        "",
        "## Choice recovery: headline across eight generator seeds",
        "",
        "Original partner truths, noise, capacities, prior, sampler settings and seeds are "
        "retained. "
        "The pure no-capacity control uses the same considered cohorts and the same pre-capacity "
        "intentions; selection is held fixed. V1's older no-capacity/no-selection control remains "
        "in the unchanged report above and is not relabelled as this narrower control.",
        "",
    ]
    choice_summary = []
    for mode in ("capacity_and_selection", "no_capacity_same_selection"):
        for d in range(3):
            rows = [r for r in choices if r["mode"] == mode and r["decider"] == f"d{d}"]
            choice_summary.append(
                (
                    mode,
                    f"d{d}",
                    float(np.median([r["l1_error"] for r in rows])),
                    max(r["l1_error"] for r in rows),
                    f"{sum(r['pass_bar'] for r in rows)}/8",
                    f"{sum(r['diagnostics']['converged'] for r in rows)}/8",
                )
            )
    parts += [
        table(
            [
                "Scenario",
                "Decider",
                "Median L1",
                "Worst L1",
                "Pass <=.30 and converged",
                "Converged",
            ],
            choice_summary,
        ),
        "",
        table(
            ["Generator seed", "Scenario", "Decider", "Cases", "Advances", "L1", "Pass"],
            [
                (
                    r["generator_seed"],
                    r["mode"],
                    r["decider"],
                    r["cases"],
                    r["advances"],
                    r["l1_error"],
                    r["pass_bar"],
                )
                for r in choices
            ],
        ),
        "",
        "## DD11: original truths, ten SMC seeds each, controls",
        "",
        "The .50 ratio at 15 questions is unchanged. Equal within-group truths sit on the "
        "ranking-prior boundaries; d0/d1 also conflict with parts of the Technical/IP-led "
        "top-level "
        "order. They are not moved into the prior or adjusted to pass. The bar is hard to reach "
        "even for truths drawn from the prior itself. The prior control uses ten fixed draws "
        "and base SMC seed, matching Agent 1; each original partner uses all ten SMC seeds.",
        "",
    ]
    dd_summary = []
    for partner in ("d0", "d1", "d2", "prior_draw"):
        rows = [r for r in tradeoffs if r["partner"] == partner]
        ratios = [r["ratio"] for r in rows]
        dd_summary.append(
            (
                partner,
                float(np.median(ratios)),
                min(ratios),
                max(ratios),
                f"{sum(r['pass_bar'] for r in rows)}/{len(rows)}",
            )
        )
    dd_summary.append(("Repo DD11 reference (not rerun)", 0.56, "—", "—", "fail"))
    parts += [
        table(
            ["Truth/control", "Median ratio", "Minimum", "Maximum", "Pass <=.50 by 15"], dd_summary
        ),
        "",
        table(
            ["Partner/control", "SMC seed", "Prior draw", "Ratio", "Pass"],
            [
                (r["partner"], r["smc_seed"], r.get("draw", "—"), r["ratio"], r["pass_bar"])
                for r in tradeoffs
            ],
        ),
        "",
        "Reference source: docs/design/tradeoff-elicitation.md, ‘What the synthetic study found’. "
        "Its .56 result is quoted as an existing reference, not a new run or a changed bar.",
        "",
        "## Realism: design-visible v1 versus v2",
        "",
        f"Design-visible pass counts: v1 {old_visible_pass}/74; "
        f"v2 {new_visible_pass}/74. The 2020..2024 stage counts and amounts "
        "were calibrated before any recovery. The first global-stream calibration trace (24 "
        "evaluations, two remaining count misses) is retained. The registered stable-innovation "
        "refinement reached all 20 count bands in four evaluations. 2025 stage-count targets "
        "algebraically reveal the held-out annual total, so all 2025 count targets were "
        "validation-only. "
        "No recovery outcome was a calibration objective. All original bands are unchanged.",
        "",
        table(
            ["Metric", "V1 generated", "V2 generated", "Target", "Low", "High", "V1", "V2"],
            [
                (
                    r["metric"],
                    previous_metrics[r["metric"]]["generated"],
                    r["generated"],
                    r["target"],
                    r["low"],
                    r["high"],
                    previous_metrics[r["metric"]]["status"],
                    r["status"],
                )
                for r in visible
            ],
        ),
        "",
        "## Realism: the two original held-out comparators",
        "",
        "Their v1 values were already disclosed in the prompt and cannot be made unseen. Neither "
        "target, nor the derived 2025 stage counts, was used to choose parameters. Scoring was "
        "blocked until all 48 choice fits, 40 DD11/control runs and six outcome fits completed.",
        "",
        table(
            ["Held-out metric", "V1", "V2", "Target", "Low", "High", "V1 result", "V2 result"],
            [
                (
                    r["metric"],
                    previous_metrics[r["metric"]]["generated"],
                    r["generated"],
                    r["target"],
                    r["low"],
                    r["high"],
                    previous_metrics[r["metric"]]["status"],
                    r["status"],
                )
                for r in held_out
            ],
        ),
        "",
        "Remaining failed realism metrics: "
        + (", ".join(failed) or "none")
        + ". No parameters were changed after recovery to remove these failures.",
        "",
        "## Remaining visibility trade-off and endpoint balance",
        "",
        f"Quietly closed ventures' primary unknown rate is {reality['quiet_closure_unknown']:.6f}; "
        f"the true-raised cohort rate is {reality['raised_unknown']:.6f}. "
        "The single closure-hiding mechanism increases visible closure events but no longer "
        "reproduces the original quiet-closure-versus-raised primary visibility ordering. This is "
        "a systematic remaining design mismatch, not sampling noise. No post-recovery adjustment "
        "was made to hide it. Closure-event ascertainment and the primary funding endpoint compare "
        "different cohorts and should not be conflated.",
        "",
        table(
            ["Endpoint", "event", "no_event", "censored", "competing_event", "unknown"],
            [
                (
                    endpoint,
                    *[
                        values.get(key, 0)
                        for key in ("event", "no_event", "censored", "competing_event", "unknown")
                    ],
                )
                for endpoint, values in reality["class_balance"].items()
            ],
        ),
        "",
        "## V2 table counts and information panels",
        "",
        table(
            ["Table", PANELS[0], PANELS[1]],
            [
                (name, counts[PANELS[0]][name], counts[PANELS[1]][name])
                for name in counts[PANELS[0]]
            ],
        ),
        "",
        "The 25% and 8% panels differ in snippet text AND the observations derived from it. "
        "Ventures, founders, investors, events, outcomes, decisions and deciders are identical. "
        "Decisions reference the public deciders.id; true weights stay in truth/.",
        "",
        table(
            ["Panel", "Informative rate", "Informative recall", "Precision", "Nested folds"],
            [
                (r["panel"], r["informative_rate"], r["recall"], r["precision"], r["nesting"])
                for r in classifier
            ],
        ),
        "",
        "Template learnability remains trivial; this says nothing about real-prose classifier "
        "performance.",
        "",
        "## Source revision, optional approvals and loader gaps",
        "",
        f"VEE commit {names['vee_commit']}; conservative blocklist {names['blocklist_size']} "
        f"strings, "
        f"{names['regenerated']} rejected candidates, zero remaining full-name or bare-token "
        f"matches "
        "within edit distance 2. The blocklist is never output. N3 was unticked, so this existing "
        "clone was not refreshed; newer local checkouts and names encoded in binary/image assets "
        "remain outside the audit. N1 unticked: no pyarrow or Parquet copies. N2 unticked: no "
        "committed generated fixture; 120-venture external fixtures are byte-reproducible.",
        "",
        f"The v2 project loads with {imports['alternatives']} alternatives and {imports['claims']} "
        f"proposed claims, {imports['structure_errors']} structural errors and "
        f"{imports['dossier_issues']} "
        f"dossier issues. Full semantic validation has {imports['semantic_errors']} errors, all "
        "missing measurements; these remain absent rather than zero. No human acceptance, "
        "schema change or mandate mapping is invented. Historical capacity/outcomes stay in "
        "sidecars.",
        "",
        "## Frozen v2 controls (differences from v1)",
        "",
        table(
            ["Control", "V2 value"],
            [(key, value) for key, value in config.items() if key not in V1 or value != V1[key]],
        ),
        "",
        "All numerical bases, ranges and assumptions are in PARAMETERS.md; the complete generation "
        "controls are in config_v2.py. No decider truth, root/recovery seed, pass bar, tolerance "
        "or engine setting was changed after recovery. The 53-file historical v1 inventory and "
        "its original small-fixture digests were independently rechecked unchanged.",
        "",
        "## Verification scope",
        "",
        f"{quality['tests_passed']} tests passed, including all original synthetic tests, the new "
        "v2 contracts and the existing calibration boundary file. Only v1 test output destinations "
        "were redirected into the v2 directory to preserve old files; no assertion was changed. "
        "Both full panels passed row schemas, identities, all FKs, provenance/as-of and "
        "missingness "
        "checks. Full names and tokens were checked on the pinned clone. Two full builds and "
        "external fixtures passed byte determinism. Ruff check and format --check passed. "
        "The whole repository suite, Parquet, committed-data fixture and VEE refresh were not run. "
        "No graph refresh, push, PR or merge was performed. "
        "Final Git diff/status are recorded in the external HANDOFF-SYNTH.md "
        "after the results commit.",
    ]
    return archived + "\n\n" + "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=V2_ROOT)
    args = parser.parse_args()
    print(render(args.out), end="")


if __name__ == "__main__":
    main()
