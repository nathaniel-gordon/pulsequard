# PulseQuard — AIOps Anomaly Detection & Alert Streaming

> Real-time infrastructure health monitoring powered by statistical anomaly detection. PulseQuard watches metric streams, detects deviations using ensemble signals, and streams prioritized alerts — so on-call engineers see the signal, not the noise.

## What PulseQuard Does

- **Stream ingestion** — pluggable metric adapters (Prometheus-format, CSV replay, synthetic)
- **Ensemble detector** — z-score + IQR + trend-break; configurable sensitivity per metric
- **Alert deduplication** — suppresses flapping; groups correlated spikes into single incidents
- **Severity scoring** — P1/P2/P3 classification based on deviation magnitude and duration
- **Observer dataflow** — reactive pipeline; new detectors subscribe without touching core

## Architecture

```
MetricStream
    └─> EnsembleDetector   (z-score, IQR, trend-break)
    └─> AlertDeduplicator  (flap suppression, correlation window)
    └─> SeverityClassifier (P1/P2/P3)
    └─> ObserverBus        (fan-out to downstream consumers)
    └─> StreamWatch CLI    (live terminal dashboard)
```

## Quickstart

```bash
python -m aad demo          # run streaming anomaly watch demo
python -m aad watch --metrics metrics.csv --window 60
```

## Test

```bash
python tests/test_smoke.py
```

---

## 👤 Author & Contact

- **Author**: Nathaniel Gordon
- **Role**: Senior AI & Machine Learning Engineer
- **GitHub**: [github.com/nathaniel-gordon](https://github.com/nathaniel-gordon)
- **Portfolio / Upwork**: [upwork.com/freelancers/~015fe5a704f8943797](https://www.upwork.com/freelancers/~015fe5a704f8943797)
- **Email**: nathanielgordon346@gmail.com
- **Location**: Tallahassee, FL, USA
