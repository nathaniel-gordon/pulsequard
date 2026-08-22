"""Detection: hour-of-week robust baselines (median/MAD z), EWMA level-shift detector."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .datagen import PER_DAY, STEP_MIN


def robust_zscores(values: np.ndarray, ts_idx: np.ndarray, z_clip: float = 25.0) -> np.ndarray:
    """z vs the median/MAD of the same hour-of-week bucket (seasonal-aware, outlier-robust)."""
    how = ((ts_idx * STEP_MIN) // 60) % (24 * 7)   # hour-of-week bucket
    z = np.zeros_like(values, dtype=float)
    for bucket in np.unique(how):
        mask = how == bucket
        med = np.median(values[mask])
        mad = np.median(np.abs(values[mask] - med)) * 1.4826
        mad = max(mad, 1e-6, abs(med) * 0.01)
        z[mask] = (values[mask] - med) / mad
    return np.clip(z, -z_clip, z_clip)


def ewma_level_shift(z: np.ndarray, span: int = 36, z_sustained: float = 2.2) -> np.ndarray:
    """Flag sustained level shifts on the deseasonalized z-series.

    A true level shift keeps the seasonal z persistently offset from 0; smoothing with an
    EWMA suppresses point noise, so |EWMA(z)| above threshold means a sustained regime change.
    """
    smoothed = pd.Series(z).ewm(span=span, adjust=False).mean()
    return (smoothed.abs() > z_sustained).to_numpy()


def detect_anomalies(df: pd.DataFrame, z_threshold: float = 5.0,
                     min_run: int = 2) -> pd.DataFrame:
    """Per-series point anomalies with flapping suppression (>= min_run consecutive points).

    Returns rows: ts_idx, service, metric, value, z, kind (spike|level_shift).
    """
    out = []
    for (svc, met), g in df.groupby(["service", "metric"]):
        g = g.sort_values("ts_idx")
        vals = g["value"].to_numpy(dtype=float)
        idx = g["ts_idx"].to_numpy()
        z = robust_zscores(vals, idx)
        flag = np.abs(z) >= z_threshold
        # suppress flapping: keep only runs of >= min_run
        keep = np.zeros_like(flag)
        run = 0
        for i, f in enumerate(flag):
            run = run + 1 if f else 0
            if run >= min_run:
                keep[i - run + 1:i + 1] = True
        shifts = ewma_level_shift(z)
        for i in np.where(keep | shifts)[0]:
            out.append({"ts_idx": int(idx[i]), "service": svc, "metric": met,
                        "value": float(vals[i]), "z": round(float(z[i]), 2),
                        "kind": "level_shift" if shifts[i] and not keep[i] else "spike"})
    return pd.DataFrame(out).sort_values("ts_idx").reset_index(drop=True) if out else \
        pd.DataFrame(columns=["ts_idx", "service", "metric", "value", "z", "kind"])
