# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""Version-specific additions; original tests and bars remain intact."""

from experiments.synthetic_nz.build_v21 import PANELS, V2_ROOT, load_truth
from experiments.synthetic_nz.closure_hiding import probability
from experiments.synthetic_nz.common import read_csv
from experiments.synthetic_nz.config_v21 import CONFIG
from experiments.synthetic_nz.v2_power import endpoint_rows
from experiments.synthetic_nz.v21_mnar import sensitivity


def test_registered_quiet_mechanism_and_visible_events():
    assert probability(CONFIG, False) == 0.78
    assert abs(probability(CONFIG, True) - 0.90) < 1e-15
    truth = load_truth(V2_ROOT)
    for event in truth["events"]:
        if event["event_type"] == "closure":
            p = probability(CONFIG, truth["ventures"][event["venture_id"]]["quiet"])
            assert event["ever_reported"] == (
                truth["closure_hiding_uniforms"][event["venture_id"]] >= p
            )
            assert event["report_probability"] == 1 - p
    assert (
        sum(
            r["endpoint"] == "closed" and r["status"] == "event"
            for r in read_csv(V2_ROOT / PANELS[0] / "outcomes.csv")
        )
        >= 30
    )


def test_equal_count_sweep_changes_who_is_hidden():
    truth = load_truth(V2_ROOT)
    sweep = sensitivity(endpoint_rows(truth), truth)["sweep"]
    assert len(sweep) == 5
    for row in sweep:
        a, b = row["fits"]
        assert a["events"] == b["events"]
        assert row["changed_hidden_identities"] > 0
