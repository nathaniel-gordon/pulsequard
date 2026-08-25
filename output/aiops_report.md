# AIOps Anomaly Report

Evaluation: `{'true_incidents': 4, 'detected_incidents': 10, 'recall': 1.0, 'precision': 0.9, 'raw_anomaly_points': 464, 'noise_reduction': '464 points -> 10 incidents (46:1)'}`

## Incidents

|   id | severity   |   start_idx |   duration_min | services   |   series |   peak_z | kinds             |   points |
|-----:|:-----------|------------:|---------------:|:-----------|---------:|---------:|:------------------|---------:|
|    1 | SEV3       |           0 |             30 | db         |        1 |      3   | level_shift       |        6 |
|    2 | SEV1       |        2116 |            265 | api,db     |        4 |     25   | level_shift,spike |      182 |
|    3 | SEV1       |        3749 |            265 | api,cache  |        2 |     21.7 | level_shift,spike |       94 |
|    4 | SEV2       |        5140 |            205 | web        |        1 |     25   | level_shift,spike |       41 |
|    5 | SEV3       |        5672 |            110 | db         |        1 |      3.7 | level_shift       |       22 |
|    6 | SEV3       |        5701 |             30 | db         |        1 |      3.5 | level_shift       |        6 |
|    7 | SEV3       |        5851 |             60 | db         |        1 |      4.1 | level_shift       |       11 |
|    8 | SEV3       |        5893 |            325 | db         |        1 |      4.9 | level_shift       |       65 |
|    9 | SEV3       |        5965 |            105 | db         |        1 |      4.2 | level_shift       |       21 |
|   10 | SEV3       |        5996 |             80 | db         |        1 |      4.4 | level_shift       |       16 |

## Injected ground truth

|   start |   end | services   | kind              |
|--------:|------:|:-----------|:------------------|
|    2116 |  2134 | api,db     | db_saturation     |
|    3749 |  3773 | api,cache  | cache_degradation |
|    5140 |  5152 | web        | web_error_burst   |
|    5472 |  6047 | db         | level_shift       |
