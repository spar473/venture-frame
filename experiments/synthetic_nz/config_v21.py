# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""Frozen v2.1 controls; see committed V2_1_DESIGN.md."""

from copy import deepcopy

from .config_v2 import CONFIG as V2_CONFIG

CONFIG = deepcopy(V2_CONFIG)
CONFIG.update(
    config_version="synthetic-nz.v2.1",
    thesis_version="synthetic-v2.1",
    closure_hiding_probability=0.78,
    closure_quiet_multiplier=15 / 13,
)
