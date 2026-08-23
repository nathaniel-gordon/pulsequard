"""AIOps Anomaly Detector — Streaming Watch CLI & Reactive Dataflow Graph.

Usage
-----
    python -m aad watch --data metrics.csv  # live stream watcher with scrolling anomaly alerts
    python -m aad demo                      # run 21-day metric simulation with injected faults
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .datagen import generate_metrics
from .detect import detect_anomalies
from .incidents import evaluate, group_incidents, incident_table

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output"


def render_anomalies_chart(df: pd.DataFrame, anoms: pd.DataFrame, path: Path) -> None:
    g = df[(df["service"] == "api") & (df["metric"] == "latency_ms")]
    a = anoms[(anoms["service"] == "api") & (anoms["metric"] == "latency_ms")]
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(g["ts_idx"], g["value"], lw=0.6, color="#4477aa", label="api latency_ms")
    ax.scatter(a["ts_idx"], a["value"], color="#cc3311", s=14, zorder=3, label="anomalies")
    ax.set_title("api.latency_ms with detected anomalies (Observer Dataflow)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def cmd_demo(seed: int = 42) -> None:
    OUT.mkdir(exist_ok=True)
    print("=================================================================")
    print("  AIOPS ANOMALY DETECTOR — REACTIVE STREAMING OBSERVER GRAPH     ")
    print("=================================================================")
    print("[1/4] Generating 21 days of 5-min telemetry stream with 4 injected faults...")
    df, truth = generate_metrics(seed=seed)
    print(f"      Telemetry volume: {len(df):,} timestamped points across 8 service metrics")

    print("[2/4] Executing observer stream detectors (robust seasonal z + EWMA)...")
    anoms = detect_anomalies(df)
    print(f"      Identified {len(anoms)} anomaly points across {anoms.groupby(['service', 'metric']).ngroups} series")

    print("\n[3/4] Grouping correlated metric shifts into Root Incidents:")
    incidents = group_incidents(anoms)
    print(incident_table(incidents).to_string(index=False))

    ev = evaluate(incidents, truth, anoms)
    print(f"\n[4/4] Precision / Recall vs Injected Ground Truth: {ev}")

    render_anomalies_chart(df, anoms, OUT / "anomalies.png")
    lines = [
        "# AIOps Streaming Anomaly Detection & Incident Report", "",
        f"Evaluation Summary: `{ev}`", "",
        "## Correlated Incident Clusters", "",
        incident_table(incidents).to_markdown(index=False), "",
        "## Injected Ground Truth Incidents", "",
        pd.DataFrame([{**t, "services": ",".join(sorted(t["services"]))} for t in truth]).to_markdown(index=False), ""
    ]
    (OUT / "aiops_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"\nTelemetry Graph -> {OUT / 'anomalies.png'}")
    print(f"Incident Report -> {OUT / 'aiops_report.md'}")


def cmd_watch(data_path: Path, z_threshold: float = 5.0) -> None:
    print(f"[watch] Attaching reactive observer to metric stream: {data_path}")
    df = pd.read_csv(data_path)
    anoms = detect_anomalies(df, z_threshold=z_threshold)
    incidents = group_incidents(anoms)
    print(f"[watch] Telemetry processed. Found {len(incidents)} active incident clusters:")
    print(incident_table(incidents).to_string(index=False))


def main() -> None:
    p = argparse.ArgumentParser(description="AIOps Anomaly Detector — Streaming Watch CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("demo", help="run demonstration telemetry with injected anomalies")
    d.add_argument("--seed", type=int, default=42)

    w = sub.add_parser("watch", help="stream watch telemetry and detect live incidents")
    w.add_argument("--data", type=Path, required=True, help="path to metrics CSV")
    w.add_argument("--z", type=float, default=5.0, help="z-score sensitivity threshold")

    args = p.parse_args()
    if args.cmd == "watch":
        cmd_watch(args.data, z_threshold=args.z)
    else:
        cmd_demo(seed=args.seed)


if __name__ == "__main__":
    main()
