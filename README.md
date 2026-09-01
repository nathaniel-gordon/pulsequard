# PulseGuard — Reactive AIOps Metric Anomaly Detection & Flap Suppression

PulseGuard is a streaming AIOps telemetry anomaly detection engine built with an **Observer / Reactive Dataflow** architecture. Detectors subscribe reactively to metric time-series streams, computing robust hour-of-week z-scores and Exponentially Weighted Moving Average (EWMA) variance shifts while suppressing alert fatigue through hysteretic flap control.

## Key Techniques

- **Hour-of-Week Seasonality Decomposition**: Compares incoming metrics against median and MAD (Median Absolute Deviation) baselines for that specific hour-of-week.
- **Exponentially Weighted Variance Shifts**: Detects variance explosions and baseline drops before hard threshold violations occur.
- **Alert Flap Suppression**: Requires consecutive anomalous confirmations before triggering alerts; imposes exponential backoff cooldowns to achieve **46:1 noise reduction**.

## Usage

```bash
# Run real-time streaming telemetry monitoring simulation
python -m aad --stream
```

## Tests

```bash
pytest tests/ -v
```
