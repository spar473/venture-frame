"""Read-only attainable MAVT bounds; unknown measurements remain unknown in the project.

Two temporary endpoint completions reuse the normal evaluator. Only missing qualitative
cells are supported: numeric/local anchors are refused rather than guessed. Existing ratings,
weights and the selected scenario are held fixed. No midpoint, rank or probability is produced.
"""

import math
from typing import Literal

from mcda_studio.domain.common import DomainModel, Id
from mcda_studio.domain.criteria import QualitativeValueFunction
from mcda_studio.domain.measurements import Performance
from mcda_studio.domain.preferences import AnalysisConfiguration
from mcda_studio.domain.project import Project
from mcda_studio.domain.results import MavtResult
from mcda_studio.methods.base import validate_analysis
from mcda_studio.methods.mavt.aggregation import TIE_TOL
from mcda_studio.services.analysis_service import evaluate_project

BASIS = (
    "Attainable score ranges at the selected fixed weights: each unknown qualitative rating "
    "can independently take any level on its stated scale. Entered ratings are held fixed, "
    "including unreviewed proposals. These are not confidence intervals, ranks or probabilities. "
    "Coverage is the weight attached to entered ratings, not source reliability."
)


class BoundsRow(DomainModel):
    alternative_id: Id
    name: str
    lower: float
    upper: float
    covered_weight: float
    rated_cells: int
    total_cells: int
    missing_criteria: list[Id]
    above: list[Id]


class ScreeningBounds(DomainModel):
    status: Literal["available", "unavailable"]
    reason: str = ""
    basis: str = BASIS
    weight_profile_id: Id | None = None
    scenario_id: Id | None = None
    rows: list[BoundsRow] = []
    #: How to list the rows: highest lowest-attainable score first, then highest upper bound, then
    #: project order. A listing order for reading, not a rank; ``rows`` keep the project's order.
    listing_order: list[Id] = []


def attainable_results(
    project: Project, configuration: AnalysisConfiguration
) -> tuple[MavtResult, MavtResult] | str:
    """The lowest and highest attainable evaluations, or why there are none."""
    cfg = configuration.model_copy(update={"method": "mavt", "parameters": {}})
    report = validate_analysis(project, cfg)
    if any(issue.code != "MISSING_MEASUREMENT" for issue in report.errors):
        return "Resolve other model errors first."
    tree = project.tree()
    raw = project.performance_index()
    scenario = project.resolve_scenario(cfg)
    missing = [
        (a.id, leaf)
        for a in project.alternatives
        for leaf in tree.leaves()
        if (a.id, leaf) not in raw
    ]
    if not missing:
        return "No unknown measurements."
    endpoints: list[Project] = []
    for endpoint in (min, max):
        added: list[Performance] = []
        for alt, leaf in missing:
            node = tree.node(leaf)
            vf = (
                scenario.value_function_overrides.get(leaf, node.value_function)
                if scenario
                else node.value_function
            )
            if not isinstance(vf, QualitativeValueFunction):
                return (
                    "Score bounds support missing qualitative ratings only; numeric unknowns "
                    "need explicit measurement bounds. No numeric anchor is inferred."
                )
            label = endpoint(vf.mapping, key=lambda key: vf.mapping[key])
            added.append(Performance(alternative_id=alt, criterion_id=leaf, value=label))
        endpoints.append(
            project.model_copy(update={"performances": [*project.performances, *added]})
        )
    lower, upper = (evaluate_project(end, cfg) for end in endpoints)
    assert isinstance(lower, MavtResult) and isinstance(upper, MavtResult)
    return lower, upper


def screening_bounds(project: Project, configuration: AnalysisConfiguration) -> ScreeningBounds:
    attainable = attainable_results(project, configuration)
    if isinstance(attainable, str):
        return ScreeningBounds(status="unavailable", reason=attainable)
    lower, upper = attainable
    tree = project.tree()
    raw = project.performance_index()
    lows = {row.alternative_id: row.value for row in lower.ranking}
    highs = {row.alternative_id: row.value for row in upper.ranking}
    position = {a.id: i for i, a in enumerate(project.alternatives)}
    listing = sorted(position, key=lambda i: (-lows[i], -highs[i], position[i]))
    return ScreeningBounds(
        status="available",
        weight_profile_id=lower.weight_profile_id,
        scenario_id=lower.scenario_id,
        rows=[
            BoundsRow(
                alternative_id=a.id,
                name=a.name,
                lower=lows[a.id],
                upper=highs[a.id],
                covered_weight=math.fsum(
                    w for leaf, w in lower.global_weights.items() if (a.id, leaf) in raw
                ),
                rated_cells=sum((a.id, leaf) in raw for leaf in tree.leaves()),
                total_cells=len(tree.leaves()),
                missing_criteria=[leaf for leaf in tree.leaves() if (a.id, leaf) not in raw],
                above=[
                    b.id
                    for b in project.alternatives
                    if b.id != a.id and lows[a.id] > highs[b.id] + TIE_TOL
                ],
            )
            for a in project.alternatives
        ],
        listing_order=listing,
    )
