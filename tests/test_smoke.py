"""Smoke test: python tests/test_smoke.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from aad.datagen import generate_metrics
from aad.detect import detect_anomalies, robust_zscores
from aad.incidents import evaluate, group_incidents, incident_table


def main() -> None:
    rng = np.random.default_rng(0)
    vals = rng.normal(100, 5, 2016)
    vals[500:505] = 200
    z = robust_zscores(vals, np.arange(2016))
    assert np.abs(z[500:505]).min() > 5, "planted spike must have extreme z"
    assert np.abs(z[:400]).max() < 6, "normal points should not be extreme"

    df, truth = generate_metrics(days=21, seed=4)
    anoms = detect_anomalies(df)
    assert len(anoms) > 20, len(anoms)

    incidents = group_incidents(anoms)
    ev = evaluate(incidents, truth, anoms)
    assert ev["recall"] >= 0.75, ev
    assert ev["precision"] >= 0.5, ev
    assert ev["detected_incidents"] <= 12, f"too noisy: {ev}"

    tbl = incident_table(incidents)
    multi = tbl[tbl["services"].str.contains(",")]
    assert len(multi) >= 1, "correlated incidents must group across services"
    assert (tbl["severity"].isin(["SEV1", "SEV2", "SEV3"])).all()
    print(f"OK - {ev}")


if __name__ == "__main__":
    main()


def test_smoke():
    main()
