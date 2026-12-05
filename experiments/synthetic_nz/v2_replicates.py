# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Fixed-seed distributions; original bars, partner truths and engine settings retained."""

import hashlib
import json
from pathlib import Path

import numpy as np

from .build import simulate
from .common import LABEL, REFERENCE, read_json, validate_output, write_json
from .v2_power import expected_power, endpoint_rows


def config_digest(config):
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()


def case_arrays(shared, truth):
    assessment = {
        vid: np.asarray(values).reshape(4, 4).mean(axis=1)
        for vid, values in truth["internal_assessments"].items()
    }
    intentions = {
        row["decision_id"]: row["intended_advance"] for row in truth["decision_intentions"]
    }
    output = {"label": np.asarray(LABEL)}
    for d in range(3):
        records = [r for r in shared["decisions"] if r["decider_id"] == f"d{d}"]
        output[f"d{d}_x"] = np.asarray([assessment[r["venture_id"]] for r in records])
        output[f"d{d}_capacity"] = np.asarray(
            [r["action"] == "advance" for r in records], dtype=float
        )
        output[f"d{d}_no_capacity"] = np.asarray(
            [intentions[r["decision_id"]] for r in records], dtype=float
        )
    return output


def preflight(root, config, base_shared, base_truth):
    from .names_v2 import NameGuardV2

    root = validate_output(root)
    status = {"config_sha256": config_digest(config), "seeds": [], "complete": False}
    for index, seed in enumerate(config["choice_generator_seeds"]):
        if index == 0:
            shared, truth = base_shared, base_truth
        else:
            shared, truth, _, _, _ = simulate(
                config, seed, REFERENCE, name_guard=NameGuardV2(REFERENCE)
            )
        power = expected_power(endpoint_rows(truth), config)
        ok = all(r["pass_gate"] for r in power)
        status["seeds"].append({"generator_seed": seed, "power": power, "pass": ok})
        write_json(root / "analysis/preflight.json", status)
        if not ok:
            raise RuntimeError(
                f"Power gate failed for registered generator seed {seed}; no recovery run"
            )
        target = validate_output(root / "analysis/choice-inputs" / f"seed-{seed}.npz")
        target.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(target, **case_arrays(shared, truth))
        print(f"preflight {index + 1}/8 seed={seed}: power gate passed", flush=True)
    status["complete"] = True
    write_json(root / "analysis/preflight.json", status)
    return status


def require_preflight(root, config):
    status = read_json(root / "analysis/preflight.json")
    assert status["complete"] and len(status["seeds"]) == 8, (
        "All eight power gates must precede recovery"
    )
    assert status["config_sha256"] == config_digest(config), "Configuration changed after preflight"
    assert all(row["pass"] for row in status["seeds"])


def choice_seed(root, config, index):
    from mcda_studio.calibration import choices, report, sampler
    from mcda_studio.methods.nested_dirichlet import make_prior

    require_preflight(root, config)
    seed = config["choice_generator_seeds"][index]
    records = []
    with np.load(
        root / "analysis/choice-inputs" / f"seed-{seed}.npz", allow_pickle=False
    ) as inputs:
        assert str(inputs["label"]) == LABEL
        for mode, suffix in (
            ("capacity_and_selection", "capacity"),
            ("no_capacity_same_selection", "no_capacity"),
        ):
            for d, truth in enumerate(config["decider_weights"]):
                x, y = inputs[f"d{d}_x"], inputs[f"d{d}_{suffix}"]
                ids = ["team", "problem_solution", "market", "traction"]
                prior = make_prior(
                    ids,
                    {None: ids},
                    {key: 0.25 for key in ids},
                    {None: config["choice_prior_kappa"]},
                )
                data = choices.ChoiceData.build(x, np.ones_like(x), y, list(range(4)))
                settings = sampler.SamplerSettings(seed=config["recovery_seed"] + d)
                chains = sampler.run(
                    choices.choice_problem(prior, data, float(np.clip(y.mean(), 0.001, 0.999))),
                    settings,
                )
                diagnostics = report.diagnose(prior, chains)
                weights = chains.weights.reshape(-1, 4)
                error = float(np.abs(weights.mean(axis=0) - truth).sum())
                records.append(
                    dict(
                        generator_seed=seed,
                        sampler_seed=settings.seed,
                        mode=mode,
                        decider=f"d{d}",
                        cases=len(y),
                        advances=int(y.sum()),
                        truth=truth,
                        estimated=weights.mean(axis=0).tolist(),
                        posterior_sd=weights.std(axis=0).tolist(),
                        l1_error=error,
                        bar=config["recovery_l1_bar"],
                        pass_bar=diagnostics.converged and error <= config["recovery_l1_bar"],
                        diagnostics=diagnostics.model_dump(mode="json"),
                    )
                )
                write_json(root / "analysis/choices" / f"seed-{seed}.json", records)
                print(
                    f"choice seed={seed} {mode} d{d}: L1={error:.4f}, "
                    f"converged={diagnostics.converged}",
                    flush=True,
                )
    return records


def neutral_project():
    from mcda_studio.domain.project import Project

    from .to_project import definitions

    criteria, profiles = definitions()
    alternatives = [
        dict(id="reference_a", name="Synthetic reference A"),
        dict(id="reference_b", name="Synthetic reference B"),
    ]
    performances = []
    for alternative in alternatives:
        for criterion in criteria:
            scale = criterion["scale"]
            if scale:
                value = (
                    scale["labels"][len(scale["labels"]) // 2]
                    if scale["labels"]
                    else (scale["lower"] + scale["upper"]) / 2
                )
                performances.append(
                    dict(
                        alternative_id=alternative["id"], criterion_id=criterion["id"], value=value
                    )
                )
    return Project.model_validate(
        dict(
            id="synthetic_reference",
            title="Synthetic trade-off reference",
            description=LABEL,
            alternatives=alternatives,
            criteria=criteria,
            weight_profiles=profiles,
            performances=performances,
        )
    )


def tradeoff_context():
    from mcda_studio.services import tradeoff_service as service

    project = neutral_project()
    context = service.context(project, "technical_ip", "ranking")
    contrasts = np.asarray([candidate.contrast for candidate in service.candidates(context)])
    return project, context, contrasts


def curve(context, contrasts, truth, seed, config):
    from mcda_studio.methods import tradeoff as method

    settings = method.SmcSettings(seed=seed)
    state = method.SmcState.start(context.prior, settings)
    asked, errors = set(), []
    for question in range(config["dd11_questions"] + 1):
        errors.append(float(np.abs(state.weights.mean(axis=0) - truth).sum()))
        if question == config["dd11_questions"]:
            break
        index = method.select_question(method.answer_probabilities(state.weights, contrasts), asked)
        if index is None:
            break
        asked.add(index)
        contrast = contrasts[index]
        answer = contrast if truth @ contrast >= 0 else -contrast
        assert state.add(answer, settings.moves) > 0, "Truthful answer emptied SMC particles"
    ratio = errors[-1] / errors[0]
    return dict(
        smc_seed=seed,
        l1_curve=errors,
        ratio=ratio,
        questions=len(errors) - 1,
        pass_bar=len(errors) == 16 and ratio <= 0.5,
        particles=settings.particles,
        moves=settings.moves,
    )


def tradeoffs(root, config):
    require_preflight(root, config)
    project, context, contrasts = tradeoff_context()
    groups = ["team", "problem_solution", "market", "traction"]
    membership = {c.id: c.parent_id for c in project.criteria if c.scale is not None}
    records = []
    for d, group_weights in enumerate(config["decider_weights"]):
        truth = np.asarray(
            [group_weights[groups.index(membership[leaf])] / 4 for leaf in context.prior.leaf_ids]
        )
        for seed in config["smc_seeds"]:
            records.append(
                curve(context, contrasts, truth, seed, config)
                | dict(partner=f"d{d}", truth=truth.tolist())
            )
            write_json(root / "analysis/tradeoffs.json", records)
            print(f"tradeoff d{d} seed={seed}: ratio={records[-1]['ratio']:.4f}", flush=True)
    rng = np.random.default_rng(config["prior_truth_seed"])
    truths = context.prior.global_weights(context.prior.sample(rng, config["prior_truth_draws"]))
    for index, truth in enumerate(truths):
        records.append(
            curve(context, contrasts, truth, config["recovery_seed"], config)
            | dict(partner="prior_draw", draw=index, truth=truth.tolist())
        )
        write_json(root / "analysis/tradeoffs.json", records)
        print(f"tradeoff prior draw={index}: ratio={records[-1]['ratio']:.4f}", flush=True)
    write_json(
        root / "analysis/dd11-reference.json",
        dict(
            ratio=config["dd11_reference_ratio"],
            bar=config["dd11_ratio_bar"],
            pass_bar=False,
            rerun=False,
            source="docs/design/tradeoff-elicitation.md: What the synthetic study found",
        ),
    )
    return records
