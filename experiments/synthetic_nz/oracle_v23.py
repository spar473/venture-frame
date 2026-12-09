# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Panel v2.3 synthetic-only oracle outcomes; see DESIGN_V2_3.md section 2.1.

SYNTHETIC-ONLY ORACLE, NEVER A PRODUCT FEATURE, NEVER EVIDENCE ABOUT NZ. These outcomes come from
the v2.1 generator's own truth files, which no real screen could ever see. They exist only to check
the replay pipeline against what the generator planted. The rating and interval code never import
this module.
"""

import numpy as np

from .build_v21 import V2_ROOT
from .common import read_json
from .replay_demo import future_exclusion

ORACLE_LABEL = "synthetic-only oracle, never a product feature, never evidence about NZ"
PRIMARY = "next_priced_round_36m"


def funding_propensity(truth=V2_ROOT / "truth"):
    """O1: eta_f[v] = funding_coef . (traits - 0.5) + sector_shift + frailty (build.py 224-225)."""
    coef = np.asarray(read_json(truth / "coefficients.json")["funding_coef"], dtype=float)
    ventures = read_json(truth / "ventures.json")
    return {
        vid: float(coef @ (np.asarray(v["traits"], dtype=float) - 0.5))
        + float(v["sector_shift"])
        + float(v["frailty"])
        for vid, v in sorted(ventures.items())
    }


def truth_rows(truth=V2_ROOT / "truth", endpoint=PRIMARY):
    return {
        r["venture_id"]: r for r in read_json(truth / "outcomes.json") if r["endpoint"] == endpoint
    }


def true_events(rows_by_venture, ids, cutoff):
    """O2: truth status `event` (reported or not) among cases passing the v2.2 exclusion rule.

    Returns (cases, censored): cases maps venture id to 0/1; truth-censored rows count as 0.
    """
    cases, censored = {}, 0
    for vid in ids:
        row = rows_by_venture.get(vid)
        if row is None or future_exclusion(row, cutoff) is not None:
            continue
        cases[vid] = int(row["status"] == "event")
        censored += row["status"] == "censored"
    return cases, censored
