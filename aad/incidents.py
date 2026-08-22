"""Incident consolidation: group point anomalies into cross-service incidents."""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from .datagen import STEP_MIN


@dataclass
class Incident:
    incident_id: int
    start: int
    end: int
    series: set = field(default_factory=set)
    services: set = field(default_factory=set)
    peak_z: float = 0.0
    kinds: set = field(default_factory=set)
    points: int = 0

    @property
    def severity(self) -> str:
        if len(self.services) >= 2 and self.peak_z >= 10:
            return "SEV1"
        if self.peak_z >= 8 or len(self.services) >= 2:
            return "SEV2"
        return "SEV3"

    @property
    def duration_min(self) -> int:
        return (self.end - self.start + 1) * STEP_MIN


def group_incidents(anoms: pd.DataFrame, gap_steps: int = 6) -> list[Incident]:
    """Merge anomaly points into incidents when separated by <= gap_steps (any series)."""
    if anoms.empty:
        return []
    incidents: list[Incident] = []
    cur: Incident | None = None
    for _, r in anoms.sort_values("ts_idx").iterrows():
        if cur is None or r["ts_idx"] - cur.end > gap_steps:
            cur = Incident(len(incidents) + 1, int(r["ts_idx"]), int(r["ts_idx"]))
            incidents.append(cur)
        cur.end = max(cur.end, int(r["ts_idx"]))
        cur.series.add(f"{r['service']}.{r['metric']}")
        cur.services.add(r["service"])
        cur.peak_z = max(cur.peak_z, abs(float(r["z"])))
        cur.kinds.add(r["kind"])
        cur.points += 1
    return incidents


def evaluate(incidents: list[Incident], truth: list[dict], anoms: pd.DataFrame,
             tolerance: int = 8) -> dict:
    """Match detected incidents to injected ground truth (overlap within tolerance)."""
    matched_truth = set()
    matched_det = set()
    for ti, t in enumerate(truth):
        for di, d in enumerate(incidents):
            if d.start <= t["end"] + tolerance and d.end >= t["start"] - tolerance \
                    and (d.services & t["services"]):
                matched_truth.add(ti)
                matched_det.add(di)
    return {
        "true_incidents": len(truth),
        "detected_incidents": len(incidents),
        "recall": round(len(matched_truth) / max(len(truth), 1), 3),
        "precision": round(len(matched_det) / max(len(incidents), 1), 3),
        "raw_anomaly_points": len(anoms),
        "noise_reduction": f"{len(anoms)} points -> {len(incidents)} incidents "
                           f"({len(anoms) / max(len(incidents), 1):.0f}:1)",
    }


def incident_table(incidents: list[Incident]) -> pd.DataFrame:
    return pd.DataFrame([{
        "id": i.incident_id, "severity": i.severity, "start_idx": i.start,
        "duration_min": i.duration_min, "services": ",".join(sorted(i.services)),
        "series": len(i.series), "peak_z": round(i.peak_z, 1),
        "kinds": ",".join(sorted(i.kinds)), "points": i.points,
    } for i in incidents])
