# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""One hiding gate, with the quiet multiplier registered before generation."""


def probability(config, quiet, base=None):
    level = config["closure_hiding_probability"] if base is None else base
    return min(1.0, level * config.get("closure_quiet_multiplier", 1.0) ** bool(quiet))
