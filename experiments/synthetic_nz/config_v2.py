# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Panel-v2 controls, registered before any v2 data or recovery results."""

from copy import deepcopy

from .config import CONFIG as V1_CONFIG

CONFIG = deepcopy(V1_CONFIG)
CONFIG.update(
    {
        "config_version": "synthetic-nz.v2.0",
        "thesis_version": "synthetic-v2",
        "trait_sd": 2.0,
        "funding_coef": [0.8, 0.8, 0.8, 0.8],
        "closure_coef": [-0.8, -0.8, -0.8, -0.8],
        "recoverable_effects": {"funding": [True] * 4, "closure": [True] * 4, "exit": [False] * 4},
        "power_alpha": 0.05,
        "power_required": 0.80,
        "entry_stage_p": [0.16, 0.64, 0.12, 0.08],
        "pre2020_population_share": 0.85,
        "initial_tracking_delay_days": 0,
        "closure_hiding_probability": 0.60,
        "closure_hiding_sweep": [0.10, 0.30, 0.50, 0.70, 0.90],
        "visible_closure_min": 30,
        "choice_generator_seeds": [V1_CONFIG["seed"] + 1000 * k for k in range(8)],
        "smc_seeds": [V1_CONFIG["recovery_seed"] + k for k in range(10)],
        "prior_truth_seed": 20261205,
        "prior_truth_draws": 10,
        "dd11_reference_ratio": 0.56,
        "calibration_years": [2020, 2021, 2022, 2023, 2024],
        "calibration_annual_counts": [140, 175, 135, 144, 146],
        "calibration_stage_shares": [0.16, 0.65, 0.11, 0.08],
        "calibration_max_iterations": 24,
        "calibration_damping": 0.60,
        "calibration_rate_bounds": [0.03, 0.25],
        "calibration_count_tolerance": 0.35,
        "calibration_amount_scale_bounds": [0.50, 2.00],
        "round_log_sd": 0.55,
        "funding_base_by_year": None,
        "round_scale_by_year": [[1.0] * 4 for _ in range(6)],
    }
)
assert CONFIG["seed"] == V1_CONFIG["seed"]
assert CONFIG["recovery_seed"] == V1_CONFIG["recovery_seed"]
assert CONFIG["decider_weights"] == V1_CONFIG["decider_weights"]

CONFIG["independent_venture_hazards"] = True
