"""The venture screening study against independent oracles.

``sorting_oracle`` (MAVT values and classes), ``feasibility_oracle``, ``promethee_oracle`` and
``smaa_sampling_oracle`` read the project file as JSON and never import ``mcda_studio`` (checked
below in a clean interpreter); only this comparison module calls the engine. SMAA-2 is checked
two ways: exactly where the stated uncertainty allows it (the preference run, by its weight-box
vertices) and within a stated statistical bound against an independent sampler elsewhere.
"""

import importlib.util
import itertools
import json
import math
import platform
import subprocess
import sys
from datetime import date
from pathlib import Path
from types import ModuleType

import feasibility_oracle
import promethee_oracle
import pytest
import smaa_sampling_oracle
import sorting_oracle as oracle

from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.domain.preferences import AnalysisConfiguration
from mcda_studio.domain.results import MavtSortingResult, PrometheeResult, SmaaResult
from mcda_studio.services import analysis_service as svc
from mcda_studio.services import decision_record_service as decisions
from mcda_studio.services import evidence_service as evidence
from mcda_studio.services import feasibility_service as feasibility
from mcda_studio.services import starter_template_service as starters
from mcda_studio.services.questions_service import open_questions
from mcda_studio.services.screening_summary_service import screening_summary
from mcda_studio.storage.json_repository import JsonProjectRepository, to_json_text

ROOT = Path(__file__).parents[2]
EXAMPLE = ROOT / "examples" / "nz_venture_screening"
FILE = EXAMPLE / "project.json"
STARTER = ROOT / "examples" / "starter_templates" / "venture_screening_study"
PROFILES = ["technical_ip", "commercial_traction"]
CONTEXTS = [
    (profile, scenario) for profile in PROFILES for scenario in (None, "linear_market_size")
]


def _build_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("venture_study_build", EXAMPLE / "build.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _project():  # type: ignore[no-untyped-def]
    return JsonProjectRepository().load(FILE)


def _sorting(profile: str, scenario: str | None) -> MavtSortingResult:
    cfg = AnalysisConfiguration(
        method="mavt_sorting", weight_profile_id=profile, scenario_id=scenario
    )
    result = svc.evaluate_project(_project(), cfg)
    assert isinstance(result, MavtSortingResult)
    return result


def _smaa(run: str) -> SmaaResult:
    cfg = AnalysisConfiguration(method="smaa2", parameters={"uncertainty": run, "seed": 2026})
    result = svc.evaluate_project(_project(), cfg)
    assert isinstance(result, SmaaResult)
    return result


@pytest.mark.parametrize(
    "module", ["sorting_oracle", "feasibility_oracle", "promethee_oracle", "smaa_sampling_oracle"]
)
def test_the_oracles_import_nothing_from_mcda_studio(module: str) -> None:
    code = (
        f"import sys; sys.path.insert(0, sys.argv[1]); import {module}; "
        "print(sorted(m for m in sys.modules if m.split('.')[0] == 'mcda_studio'))"
    )
    run = subprocess.run(
        [sys.executable, "-I", "-c", code, str(Path(__file__).parent)],
        capture_output=True,
        text=True,
        check=True,
        encoding="utf-8",
    )
    assert run.stdout.strip() == "[]"


def test_the_shipped_files_match_the_build_script() -> None:
    build = _build_module()
    project = build.build_project()
    assert to_json_text(project) == FILE.read_text(encoding="utf-8")
    dossier = build.build_dossier(project)
    shipped = (EXAMPLE / "evidence.json").read_bytes()
    assert build._canonical(dossier.model_dump(mode="json")) == shipped
    assert (STARTER / "project.json").read_bytes() == FILE.read_bytes()
    assert (STARTER / "evidence.json").read_bytes() == shipped


def test_the_gallery_card_opens_the_study_with_its_dossier() -> None:
    template = next(t for t in starters.list_templates() if t.id == "venture_screening_study")
    assert template.title == "Venture screening"
    assert {a.kind for a in template.artifacts} == {"project", "evidence_dossier"}
    request = starters.StarterInstantiationRequest(
        template_id="venture_screening_study", mode="worked_example"
    )
    worked = starters.instantiate(request)
    assert worked.project.fingerprint() == _project().fingerprint()
    assert worked.artifacts["evidence"].value["project_fingerprint"] == _project().fingerprint()
    invented = next(t for t in starters.list_templates() if t.id == "venture_screening")
    assert invented.title == "Venture screening: evidence and model workflows (invented data)"


def test_the_mandate_branch_is_screened_not_scored() -> None:
    raw = oracle.load(FILE)
    for profile in PROFILES:
        weights = oracle.global_weights(
            raw, oracle.local_weights(raw, oracle._profile(raw, None, profile))
        )
        assert [weights[leaf] for leaf in ("hq_country", "stage", "sector")] == [0.0, 0.0, 0.0]
        assert math.fsum(weights.values()) == pytest.approx(1.0, abs=1e-12)
        result = _sorting(profile, None)
        assert [result.global_weights[leaf] for leaf in ("hq_country", "stage", "sector")] == [
            0.0
        ] * 3
        for row in result.alternatives:
            assert all(
                row.weighted_contributions[leaf] == 0.0
                for leaf in ("hq_country", "stage", "sector")
            )


@pytest.mark.parametrize(("profile", "scenario"), CONTEXTS)
def test_values_ranks_classes_and_margins_match_the_oracle(
    profile: str, scenario: str | None
) -> None:
    raw = oracle.load(FILE)
    values = oracle.overall_values(raw, scenario, profile)
    result = _sorting(profile, scenario)
    for row in result.ranking:
        assert row.value == pytest.approx(values[row.alternative_id], abs=1e-12)
        expected_rank = 1 + sum(
            1 for v in values.values() if v > values[row.alternative_id] + 1e-12
        )
        assert row.rank == expected_rank
    for a in result.assignments:
        assert a.class_id == oracle.class_of(values[a.alternative_id], raw)
        nearest = oracle.nearest_boundary(values[a.alternative_id], raw)
        assert nearest is not None and a.nearest_boundary_class_id == nearest[0]
        assert a.distance_to_nearest_boundary == pytest.approx(nearest[1], abs=1e-12)
    assert result.audit_sample is not None
    assert result.audit_sample.alternative_ids == oracle.audit_sample(values, raw)


def test_the_documented_reading_holds() -> None:
    """The README's summary of the built study; a changed rating must update both."""
    technical = {a.alternative_id: a.class_id for a in _sorting("technical_ip", None).assignments}
    commercial = _sorting("commercial_traction", None)
    assert technical["upstock"] == "prioritise_for_diligence"
    assert technical["kea_aerospace"] == "not_now"
    assert commercial.ranking[0].alternative_id == "upstock"
    hectre = next(a for a in commercial.assignments if a.alternative_id == "hectre")
    assert hectre.class_id == "monitor" and hectre.distance_to_nearest_boundary < 0.001


def test_requirements_match_the_oracle_and_only_hnry_fails() -> None:
    raw = oracle.load(FILE)
    expected = feasibility_oracle.evaluate(raw)
    result = feasibility.check_feasibility(_project())
    assert {a.alternative_id: a.status for a in result.alternatives} == {
        a: e["status"] for a, e in expected.items()
    }
    assert [a for a, e in expected.items() if e["status"] == "fail"] == ["hnry"]
    # The failing company keeps its place in every ranking.
    for profile in PROFILES:
        assert "hnry" in [r.alternative_id for r in _sorting(profile, None).ranking]


def test_promethee_flows_match_the_exact_oracle() -> None:
    raw = oracle.load(FILE)
    exact = promethee_oracle.flows(raw)
    result = svc.evaluate_project(_project(), AnalysisConfiguration(method="promethee2"))
    assert isinstance(result, PrometheeResult)
    assert sum(exact["net"].values()) == 0
    for row in result.ranking:
        assert row.value == pytest.approx(float(exact["net"][row.alternative_id]), abs=1e-12)
    codes = [d.code for d in result.diagnostics]
    assert codes.count("PROMETHEE_CRITERION_INERT") == 3  # the three mandate leaves


def test_preference_acceptability_is_exact_at_the_weight_box_vertices() -> None:
    """With only the top-level ratings uncertain, each pairwise difference is a ratio whose
    numerator is linear in the ratings, so its sign over the box is settled at the vertices."""
    raw = oracle.load(FILE)
    group = next(g for g in raw["smaa"]["groups"] if g["parent_id"] is None)
    leaders = set()
    for corner in itertools.product(*group["intervals"].values()):
        judgements = dict(oracle._profile(raw, None, None))
        judgements.update(dict(zip(group["intervals"], corner, strict=True)))
        if sum(corner) == 0:
            continue
        values = oracle.overall_values(raw, local=oracle.local_weights(raw, judgements))
        top = max(values.values())
        leaders |= {a for a, v in values.items() if v > top - 1e-12}
    result = _smaa("preference")
    rank1 = {row.alternative_id: row.ranks[0].frequency for row in result.acceptability}
    assert leaders == {"upstock"}
    assert rank1["upstock"] == 1.0
    assert all(f == 0.0 for a, f in rank1.items() if a != "upstock")


@pytest.mark.parametrize("run", ["performance", "combined"])
def test_sampled_acceptability_agrees_with_an_independent_sampler(run: str) -> None:
    """A bounded statistical check: two independent estimates of each rank-1 share must agree
    within four standard errors of their difference (plus 0.002 for rounding of ties)."""
    raw = oracle.load(FILE)
    draws = 10_000
    independent = smaa_sampling_oracle.rank_acceptability(raw, run, draws, seed=7)
    result = _smaa(run)
    assert result.samples == draws
    for row in result.acceptability:
        mine = independent[row.alternative_id][0]
        engine = row.ranks[0].frequency
        pooled = (mine + engine) / 2
        bound = 4 * math.sqrt(max(pooled * (1 - pooled), 1e-4) * 2 / draws) + 0.002
        assert abs(mine - engine) <= bound, (row.alternative_id, mine, engine, bound)
    assert result.leader_id == "upstock"


def test_the_dossier_binds_and_supports_every_entered_measurement() -> None:
    project = _project()
    dossier = EvidenceDossier.model_validate_json(
        (EXAMPLE / "evidence.json").read_text(encoding="utf-8")
    )
    assert dossier.project_fingerprint == project.fingerprint()
    preview = evidence.preview(project, dossier)
    assert preview.issues == [] and preview.missing_measurements == []
    assert len(preview.conflicting_cells) == 2 and len(preview.unreviewed_claims) == 2
    accepted = {(c.alternative_id, c.criterion_id): c for c in dossier.claims if c.review}
    entered = {(p.alternative_id, p.criterion_id): p.value for p in project.performances}
    assert set(accepted) == set(entered)
    assert all(accepted[key].value == value for key, value in entered.items())
    build = _build_module()
    replaced = {build.SOURCES[key][1] for key in build.REPLACED}
    for claim in dossier.claims:
        assert claim.source.reference.startswith(("https://", "examples/nz_venture_screening/"))
        if claim.id == "scentian_bio__route_to_market":
            assert claim.value == "Offshore markets named"
            assert claim.source.reference == build.SOURCES["nztech_sce"][1]
            assert claim.source.date == date(2026, 6, 9)
            assert claim.source.classification == "self_reported"
            assert "United States" in claim.source.description
            assert "Read on 2 December 2026." in claim.source.description
            assert "Retrieved 4 November 2026." not in claim.source.description
        elif claim.source.reference in replaced:
            # Scoop copies replaced after the as-of date: read on the replacement date instead.
            assert "Read on 2 December 2026 (replacing the 4 November copy)." in (
                claim.source.description
            )
            assert "Retrieved 4 November 2026." not in claim.source.description
        else:
            assert "Retrieved 4 November 2026." in claim.source.description
        assert claim.source.description.startswith(("Observed", "Judgement:", "Proxy:"))
        assert claim.outdated == (
            (project_date := claim.source.date) < _build_module().OUTDATED_BEFORE
        )
        assert project_date <= _build_module().AS_OF


def test_market_cells_are_the_median_of_the_listed_estimates() -> None:
    build = _build_module()
    project = _project()
    entered = {(p.alternative_id, p.criterion_id): p.value for p in project.performances}
    for alt, (_, estimates) in build.MARKETS.items():
        sizes = sorted(e[3] for e in estimates)
        half = len(sizes) // 2
        median = sizes[half] if len(sizes) % 2 else (sizes[half - 1] + sizes[half]) / 2
        assert entered[(alt, "market_size")] == median
        cells = {
            c.criterion_id: c.distribution
            for c in project.smaa.cells  # type: ignore[union-attr]
            if c.alternative_id == alt and c.criterion_id in ("market_size", "market_growth")
        }
        assert (cells["market_size"].lower, cells["market_size"].upper) == (sizes[0], sizes[-1])  # type: ignore[union-attr]


def test_the_demo_walkthrough_quotes_the_shipped_study() -> None:
    """The figures a presenter reads out are the ones the app shows (they went stale once)."""
    text = (ROOT / "docs" / "vc-demo-walkthrough.md").read_text(encoding="utf-8")
    project = _project()
    dossier = EvidenceDossier.model_validate_json(
        (EXAMPLE / "evidence.json").read_text(encoding="utf-8")
    )
    summaries, counts = {}, {}
    for profile in PROFILES:
        configuration = AnalysisConfiguration(method="mavt_sorting", weight_profile_id=profile)
        rows = screening_summary(project, configuration).rows
        summaries[profile] = {r.alternative_id: r for r in rows}
        counts[profile] = [
            len(open_questions(project, configuration, d).questions) for d in (None, dossier)
        ]
    technical, commercial = (summaries[p] for p in PROFILES)

    closest = technical["upstock"].fragility
    assert closest is not None and closest.class_after_id == "monitor"
    points = f"{100 * closest.weight_change:.1f}"  # type: ignore[operator]
    assert closest.criterion_name == "Problem severity and willingness to pay"
    assert f"{closest.criterion_name} gains {points} pts of weight*: adding {points} " in text
    queue = [r for r in technical.values() if 2 <= r.rank <= 6]
    swaps = [100 * r.fragility.weight_change for r in queue]  # type: ignore[union-attr,operator]
    assert all(r.fragility.kind == "rank" for r in queue)  # type: ignore[union-attr]
    assert f"swap for {min(swaps):.1f} to {max(swaps):.1f} points" in text
    margins = [f"{s['upstock'].margin:.4f}" for s in (technical, commercial)]
    assert f"margin widens from {margins[0]} to {margins[1]}" in text
    assert commercial["hectre"].rank == 2
    assert f"sits {commercial['hectre'].margin:.4f} below *Prioritise*" in text
    drivers = technical["upstock"].drivers
    assert f"product readiness {drivers[0].contribution:.4f}, then market size" in text
    assert f"market size {drivers[1].contribution:.4f})" in text

    no_team = project.model_copy(deep=True)
    next(p for p in no_team.weight_profiles if p.id == PROFILES[0]).judgements["team"] = 0
    trial = {
        r.alternative_id: r
        for r in screening_summary(
            no_team, AnalysisConfiguration(method="mavt_sorting", weight_profile_id=PROFILES[0])
        ).rows
    }
    assert trial["wych"].rank == 1 and trial["upstock"].rank == 2
    assert f"({trial['wych'].value:.4f} against {trial['upstock'].value:.4f})" in text

    without, with_dossier = zip(*(counts[p] for p in PROFILES), strict=True)
    assert f"has {without[0]} questions under Technical/IP-led or {without[1]} under" in text
    assert f"with it, {with_dossier[0]} or {with_dossier[1]}." in text
    readme = (EXAMPLE / "README.md").read_text(encoding="utf-8")
    assert f"lists {without[0]} questions under Technical/IP-led and {without[1]}\n" in readme
    outdated = [c.alternative_id for c in dossier.claims if c.outdated]
    assert f"{len(dossier.claims)} claims; two disputes left open" in text
    assert (
        f"{len(outdated)} claims older than a year, {outdated.count('upstock')} of them behind "
        "Upstock"
    ) in text


def test_the_decision_record_rebuilds_the_same_on_another_machine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """build.py holds the recorded machine, and leaves this one's description as it found it.

    Only the NumPy version string is set here, as in ``test_portable_outputs.py``: the build
    records the real one, so another version that draws the same numbers must not fail this test.
    """
    committed = (EXAMPLE / "decision.json").read_text(encoding="utf-8")
    results = [a["record"]["result"] for a in json.loads(committed)["analyses"]]
    recorded = [r["environment"] for r in results if "environment" in r]
    assert len(recorded) == 2 and recorded[0] == recorded[1]
    build = _build_module()
    monkeypatch.setattr("numpy.__version__", recorded[0]["numpy"])
    monkeypatch.setattr(platform, "python_version", lambda: "9.9.9")
    monkeypatch.setattr(platform, "system", lambda: "Elsewhere")
    monkeypatch.setattr(platform, "machine", lambda: "other")
    rebuilt = build.build_decision(build.build_project())
    assert build._canonical(rebuilt.model_dump(mode="json")).decode() == committed
    assert (platform.python_version(), platform.system(), platform.machine()) == (
        "9.9.9",
        "Elsewhere",
        "other",
    )


def test_the_decision_record_verifies_and_is_marked_illustrative() -> None:
    record = decisions.DecisionRecordV2.model_validate_json(
        (EXAMPLE / "decision.json").read_text(encoding="utf-8")
    )
    decisions.verify(record)
    assert record.project_fingerprint == _project().fingerprint()
    assert record.decision.selected_alternative_id == "upstock"
    assert all(s.status == "completed" for s in record.analyses)
    texts = [
        record.decision.rationale,
        *record.decision.unresolved_assumptions,
        *record.decision.review_triggers,
    ]
    assert all(text.startswith("Illustrative:") for text in texts)
    selected = next(
        a
        for a in feasibility.check_feasibility(_project()).alternatives
        if a.alternative_id == "upstock"
    )
    assert selected.status == "pass"


def test_the_starter_manifest_lists_hash_checked_files() -> None:
    manifest = json.loads((STARTER / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["source_example"] == "examples/nz_venture_screening"
    assert [a["path"] for a in manifest["artifacts"]] == ["project.json", "evidence.json"]


def test_each_claim_records_its_kind_and_judgements_drive_the_stated_uncertainty() -> None:
    """A judgement must never read as observed: the dossier, the build table and SMAA-2 agree."""
    build = _build_module()
    project = _project()
    dossier = EvidenceDossier.model_validate_json(
        (EXAMPLE / "evidence.json").read_text(encoding="utf-8")
    )
    varied = {
        (c.alternative_id, c.criterion_id)
        for c in project.smaa.cells  # type: ignore[union-attr]
        if c.distribution.kind == "categorical"
    }
    for alt, cells in build.CELLS.items():
        for leaf, (_, _, _, _, kind) in cells.items():
            claim = next(c for c in dossier.claims if c.id == f"{alt}__{leaf}")
            assert claim.source.description.startswith(f"{kind.capitalize()}:")
            scored = build.LEAF[leaf].parent != "mandate"
            assert ((alt, leaf) in varied) == (kind == "judgement" and scored), (alt, leaf)


# ---- the claims-shaken sibling -------------------------------------------------------------
SHAKEN = ROOT / "examples" / "nz_venture_screening_claims_shaken"


def test_the_claims_shaken_sibling_matches_the_build_script() -> None:
    build = _build_module()
    shaken = build.build_project(shake_company_claims=True)
    assert to_json_text(shaken) == (SHAKEN / "project.json").read_text(encoding="utf-8")
    dossier = build.build_dossier(shaken)
    assert (
        build._canonical(dossier.model_dump(mode="json")) == (SHAKEN / "evidence.json").read_bytes()
    )


def test_the_sibling_differs_only_in_naming_and_the_company_claim_cells() -> None:
    """Every field but id, title, description and SMAA-2 cells is the pinned study's; the extra
    cells are exactly the scored rubric cells read from company-reported or outdated sources."""
    build = _build_module()
    pinned = json.loads(FILE.read_text(encoding="utf-8"))
    shaken = json.loads((SHAKEN / "project.json").read_text(encoding="utf-8"))
    for key in set(pinned) | set(shaken):
        if key not in {"id", "title", "description", "smaa"}:
            assert pinned[key] == shaken[key], key
    assert shaken["smaa"]["groups"] == pinned["smaa"]["groups"]
    base = {(c["alternative_id"], c["criterion_id"]): c for c in pinned["smaa"]["cells"]}
    extra = {(c["alternative_id"], c["criterion_id"]): c for c in shaken["smaa"]["cells"]}
    assert all(extra[k] == v for k, v in base.items())
    added = set(extra) - set(base)
    assert added == set(build.company_claim_cells()) and len(added) == 25
    dossier = EvidenceDossier.model_validate_json(
        (EXAMPLE / "evidence.json").read_text(encoding="utf-8")
    )
    claims = {(c.alternative_id, c.criterion_id): c for c in dossier.claims if c.review}
    for alt, leaf in added:
        claim = claims[(alt, leaf)]
        assert not claim.source.description.startswith("Judgement:")
        assert claim.source.classification == "self_reported" or claim.outdated
        labels = build.LEAF[leaf].labels
        i = labels.index(claim.value)
        dist = extra[(alt, leaf)]["distribution"]
        assert dist["labels"] == list(labels[max(i - 1, 0) : i + 2])


def test_the_claims_shaken_reading_is_less_settled_but_upstock_still_leads() -> None:
    from mcda_studio.services.screening_robustness_service import screening_robustness

    shaken = JsonProjectRepository().load(SHAKEN / "project.json")
    expected = {"technical_ip": (0.7861, 0.8501), "commercial_traction": (0.8615, 0.911)}
    for profile, (first, prioritise) in expected.items():
        result = screening_robustness(shaken, AnalysisConfiguration(weight_profile_id=profile))
        row = next(r for r in result.rows if r.alternative_id == "upstock")
        share = next(c for c in row.classes if c.class_id == "prioritise_for_diligence")
        assert (row.first.share, share.share) == (first, prioritise), profile
        assert max(result.rows, key=lambda r: r.first.share).alternative_id == "upstock"
        assert "upstock" in result.groups[0] and len(result.groups[0]) > 1


@pytest.mark.parametrize("run", ["performance", "combined"])
def test_the_sibling_agrees_with_an_independent_sampler(run: str) -> None:
    raw = oracle.load(SHAKEN / "project.json")
    draws = 10_000
    independent = smaa_sampling_oracle.rank_acceptability(raw, run, draws, seed=7)
    cfg = AnalysisConfiguration(method="smaa2", parameters={"uncertainty": run, "seed": 2026})
    result = svc.evaluate_project(JsonProjectRepository().load(SHAKEN / "project.json"), cfg)
    assert isinstance(result, SmaaResult)
    for row in result.acceptability:
        mine = independent[row.alternative_id][0]
        engine = row.ranks[0].frequency
        pooled = (mine + engine) / 2
        bound = 4 * math.sqrt(max(pooled * (1 - pooled), 1e-4) * 2 / draws) + 0.002
        assert abs(mine - engine) <= bound, (row.alternative_id, mine, engine, bound)


# ---- the claims-haircut sibling ------------------------------------------------------------
HAIRCUT = ROOT / "examples" / "nz_venture_screening_claims_haircut"


def test_the_claims_haircut_sibling_matches_the_build_script() -> None:
    build = _build_module()
    haircut = build.build_claims_haircut()
    assert to_json_text(haircut) == (HAIRCUT / "project.json").read_text(encoding="utf-8")
    # its ratings depart from the sources on purpose, so no dossier describes them
    assert not (HAIRCUT / "evidence.json").exists()


def test_the_haircut_lowers_each_company_claim_one_level_and_changes_nothing_else() -> None:
    build = _build_module()
    pinned = json.loads(FILE.read_text(encoding="utf-8"))
    haircut = json.loads((HAIRCUT / "project.json").read_text(encoding="utf-8"))
    for key in set(pinned) | set(haircut):
        if key not in {"id", "title", "description", "performances"}:
            assert pinned[key] == haircut[key], key
    before = {(m["alternative_id"], m["criterion_id"]): m for m in pinned["performances"]}
    after = {(m["alternative_id"], m["criterion_id"]): m for m in haircut["performances"]}
    assert before.keys() == after.keys()
    changed = {k for k in before if before[k] != after[k]}
    claims = set(build.company_claim_cells())
    assert changed <= claims and len(claims) == 25 and len(changed) == 24
    for key in claims:
        labels = build.LEAF[key[1]].labels  # worst first
        was = labels.index(before[key]["value"])
        assert labels.index(after[key]["value"]) == max(was - 1, 0), key
        assert {f for f in before[key] if before[key][f] != after[key][f]} <= {"value"}, key


@pytest.mark.parametrize(
    ("profile", "klass", "second", "second_value"),
    [
        ("technical_ip", "monitor", "captivate", 0.529),
        ("commercial_traction", "prioritise_for_diligence", "wych", 0.5542),
    ],
)
def test_the_haircut_values_match_an_independent_oracle(
    profile: str, klass: str, second: str, second_value: float
) -> None:
    raw = oracle.load(HAIRCUT / "project.json")
    expected = oracle.overall_values(raw, None, profile)
    project = JsonProjectRepository().load(HAIRCUT / "project.json")
    cfg = project.analysis.model_copy(update={"weight_profile_id": profile})
    result = svc.evaluate_project(project, cfg)
    assert isinstance(result, MavtSortingResult)
    for row in result.ranking:
        assert row.value == pytest.approx(expected[row.alternative_id], abs=1e-12)
    top, runner_up = result.ranking[:2]
    value = {"technical_ip": 0.5455, "commercial_traction": 0.6244}[profile]
    assert (top.alternative_id, round(top.value, 4)) == ("upstock", value)
    assert (runner_up.alternative_id, round(runner_up.value, 4)) == (second, second_value)
    assert oracle.class_of(expected["upstock"], raw) == klass
    for a in result.assignments:
        assert a.class_id == oracle.class_of(expected[a.alternative_id], raw), a.alternative_id
    assert next(a for a in result.assignments if a.alternative_id == "upstock").class_id == klass


@pytest.mark.parametrize("profile", PROFILES)
@pytest.mark.parametrize("run", ["performance", "combined"])
def test_the_haircut_agrees_with_an_independent_sampler(run: str, profile: str) -> None:
    """The haircut's SMAA-2 shares, which the docs quote, against the independent sampler."""
    raw = oracle.load(HAIRCUT / "project.json")
    draws = 10_000
    independent = smaa_sampling_oracle.rank_acceptability(
        raw, run, draws, seed=7, profile_id=profile
    )
    cfg = AnalysisConfiguration(
        method="smaa2", weight_profile_id=profile, parameters={"uncertainty": run, "seed": 2026}
    )
    result = svc.evaluate_project(JsonProjectRepository().load(HAIRCUT / "project.json"), cfg)
    assert isinstance(result, SmaaResult)
    for row in result.acceptability:
        mine = independent[row.alternative_id][0]
        engine = row.ranks[0].frequency
        pooled = (mine + engine) / 2
        bound = 4 * math.sqrt(max(pooled * (1 - pooled), 1e-4) * 2 / draws) + 0.002
        assert abs(mine - engine) <= bound, (row.alternative_id, mine, engine, bound)


@pytest.mark.parametrize(
    ("run", "profile", "first", "top"),
    [
        ("combined", "technical_ip", 0.972, 0.9952),
        ("combined", "commercial_traction", 0.9787, 0.9966),
        ("performance", "technical_ip", 0.9394, 0.9569),
        ("performance", "commercial_traction", 0.9795, 1.0),
    ],
)
def test_the_pinned_shares_the_haircut_is_compared_with(
    run: str, profile: str, first: float, top: float
) -> None:
    """The pinned study's column in the haircut README (10,000 draws, seed 0)."""
    cfg = AnalysisConfiguration(
        weight_profile_id=profile, method="smaa2", parameters={"uncertainty": run}
    )
    result = svc.evaluate_project(JsonProjectRepository().load(FILE), cfg)
    assert isinstance(result, SmaaResult)
    upstock = next(a for a in result.acceptability if a.alternative_id == "upstock")
    assert round(upstock.ranks[0].frequency, 4) == first
    assert round(upstock.classes["prioritise_for_diligence"].frequency, 4) == top


def test_under_the_haircut_upstock_no_longer_leads_clearly() -> None:
    """The figures the sibling's README and the Case 2 brief quote (10,000 draws, seed 0)."""
    from mcda_studio.services.screening_robustness_service import screening_robustness

    project = JsonProjectRepository().load(HAIRCUT / "project.json")
    expected = {
        "technical_ip": {"wych": 0.4353, "upstock": 0.4076},
        "commercial_traction": {"upstock": 0.8101, "wych": 0.143},
    }
    for profile, shares in expected.items():
        result = screening_robustness(project, AnalysisConfiguration(weight_profile_id=profile))
        first = {r.alternative_id: r.first.share for r in result.rows}
        assert {alt: first[alt] for alt in shares} == shares, profile
        assert max(first, key=first.__getitem__) == next(iter(shares)), profile
        row = next(r for r in result.rows if r.alternative_id == "upstock")
        top = next(c for c in row.classes if c.class_id == "prioritise_for_diligence")
        assert top.share == {"technical_ip": 0.0995, "commercial_traction": 0.3602}[profile]
    held = {}
    held_top = {}
    for profile in expected:
        cfg = AnalysisConfiguration(
            weight_profile_id=profile, method="smaa2", parameters={"uncertainty": "performance"}
        )
        smaa = svc.evaluate_project(project, cfg)
        assert isinstance(smaa, SmaaResult)
        upstock = next(a for a in smaa.acceptability if a.alternative_id == "upstock")
        held[profile] = round(upstock.ranks[0].frequency, 4)
        held_top[profile] = round(upstock.classes["prioritise_for_diligence"].frequency, 4)
    assert held == {"technical_ip": 0.3482, "commercial_traction": 0.7602}
    assert held_top == {"technical_ip": 0.0279, "commercial_traction": 0.6084}
