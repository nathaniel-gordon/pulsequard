"""Synthetic service metrics (5-min resolution) with injected, labeled incidents."""
from __future__ import annotations

import numpy as np
import pandas as pd

SERIES = [  # (service, metric, base, daily_amp, noise)
    ("api", "latency_ms", 220.0, 60.0, 12.0),
    ("api", "error_rate", 0.6, 0.15, 0.12),
    ("web", "latency_ms", 180.0, 50.0, 10.0),
    ("web", "error_rate", 0.4, 0.1, 0.09),
    ("db", "latency_ms", 35.0, 8.0, 3.0),
    ("db", "cpu_pct", 45.0, 15.0, 4.0),
    ("cache", "hit_rate_pct", 92.0, 2.0, 1.0),
    ("cache", "cpu_pct", 30.0, 8.0, 3.0),
]

STEP_MIN = 5
PER_DAY = 24 * 60 // STEP_MIN


def generate_metrics(days: int = 21, seed: int = 42):
    """Returns (df, incidents): df has ts_idx, service, metric, value;
    incidents is the injected ground truth [{start, end, services, kind}]."""
    rng = np.random.default_rng(seed)
    n = days * PER_DAY
    t = np.arange(n)
    hour = (t * STEP_MIN / 60) % 24
    dow = (t * STEP_MIN // (24 * 60)) % 7
    frames = {}
    for svc, met, base, amp, noise in SERIES:
        day_shape = np.sin(2 * np.pi * (hour - 9) / 24)
        weekly = np.where(dow >= 5, -0.3, 0.0)
        vals = base + amp * (day_shape + weekly) * (0.5 if "rate" in met else 1.0) \
            + rng.normal(0, noise, n)
        if met == "hit_rate_pct":
            vals = np.clip(base + amp * weekly + rng.normal(0, noise, n), 60, 99.9)
        frames[(svc, met)] = vals

    incidents = []
    # incident 1: db saturation -> db cpu+latency, api latency+errors (correlated)
    s1 = int(n * 0.35)
    e1 = s1 + 18
    frames[("db", "cpu_pct")][s1:e1] += 45
    frames[("db", "latency_ms")][s1:e1] *= 4.0
    frames[("api", "latency_ms")][s1:e1] *= 3.2
    frames[("api", "error_rate")][s1:e1] += 5.5
    incidents.append({"start": s1, "end": e1, "services": {"db", "api"}, "kind": "db_saturation"})
    # incident 2: cache degradation -> hit rate drop, api latency up
    s2 = int(n * 0.62)
    e2 = s2 + 24
    frames[("cache", "hit_rate_pct")][s2:e2] -= 25
    frames[("api", "latency_ms")][s2:e2] *= 2.1
    incidents.append({"start": s2, "end": e2, "services": {"cache", "api"},
                      "kind": "cache_degradation"})
    # incident 3: web-only error burst (deploy issue)
    s3 = int(n * 0.85)
    e3 = s3 + 12
    frames[("web", "error_rate")][s3:e3] += 7.0
    incidents.append({"start": s3, "end": e3, "services": {"web"}, "kind": "web_error_burst"})
    # level shift: db latency +40% for the last 2 days (capacity regression, not a spike)
    s4 = n - 2 * PER_DAY
    frames[("db", "latency_ms")][s4:] *= 1.4
    incidents.append({"start": s4, "end": n - 1, "services": {"db"}, "kind": "level_shift"})

    rows = []
    for (svc, met), vals in frames.items():
        rows.append(pd.DataFrame({"ts_idx": t, "service": svc, "metric": met,
                                  "value": np.round(vals, 3)}))
    return pd.concat(rows, ignore_index=True), incidents
