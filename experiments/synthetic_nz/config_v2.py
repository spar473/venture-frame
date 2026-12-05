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

# Frozen using only 2020..2024 design-visible stage counts and amounts.
CONFIG.update(
    {
        "funding_base_by_year": [
            [0.09993287231988514, 0.0820741375589795, 0.07225430669409778, 0.08454917847417993],
            [0.12680098957663077, 0.13560748191926886, 0.05910704363499844, 0.10053695491312818],
            [0.14236031129238064, 0.13155761248730413, 0.0377173290639594, 0.038490331734289666],
            [0.21613983636279185, 0.15577962183526686, 0.045494894230538624, 0.04162250944631596],
            [0.18889509952772138, 0.21730942349566107, 0.047548886514783145, 0.0652364664323916],
            [0.18246508239429793, 0.16821555260607735, 0.04358703660309373, 0.048449769204332416],
        ],
        "round_scale_by_year": [
            [1.1906604593568053, 0.8528731305731705, 1.0222086760642854, 1.0728654447921324],
            [1.275223929321989, 0.893434418488851, 1.3048679294236083, 0.8715482422651365],
            [1.099502804831655, 0.9976001066767047, 1.1723866597639145, 1.2025344616313343],
            [0.895595105035394, 0.9550739577437078, 1.18716038556595, 0.7919327221475226],
            [0.9725128955209946, 0.9601634582271286, 1.1894487569120602, 0.9181792607279682],
            [1.0, 1.0, 1.0, 1.0],
        ],
    }
)
