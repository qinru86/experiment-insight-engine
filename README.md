# Experiment Insight Engine

A dependency-free Python and SQLite engine for importing two-variant experiment events, calculating conversion lift, testing statistical significance, and producing reproducible JSON reports.

## Why this project exists

Product experiment results are often copied between spreadsheets, calculated inconsistently, and separated from the underlying event data. This project keeps raw participant outcomes, aggregation logic, and statistical decisions in one reproducible workflow.

## Current capabilities

- Validates and imports participant-level CSV events into SQLite.
- Prevents duplicate participants within the same experiment.
- Calculates conversion rates, absolute lift, and relative lift.
- Runs a two-sided pooled two-proportion z-test.
- Reports a confidence interval for the conversion-rate difference.
- Produces a decision-oriented recommendation without hiding uncertainty.
- Uses only the Python standard library.
- Includes unit and integration tests plus GitHub Actions CI.

## Architecture

```text
CSV events
    |
    v
ExperimentService ---- validates input and coordinates analysis
    |                                      |
    v                                      v
ExperimentStore                        statistics.py
    |                               z-test and confidence interval
    v                                      |
SQLite database ---------------------------+
                                           |
                                           v
                                  JSON experiment report
```

The service layer owns the use case, the store isolates persistence, and the statistics module remains deterministic and independently testable.

## Event schema

```csv
participant_id,variant,converted
u001,control,0
u002,control,1
u003,treatment,1
```

`converted` must be `0` or `1`. Each participant can appear once per experiment.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .

experiment-insight --database demo.db import checkout-copy examples/checkout_experiment.csv
experiment-insight --database demo.db analyze checkout-copy \
  --control control --treatment treatment --output reports/checkout-copy.json
```

You can also run the module without installing the command:

```bash
PYTHONPATH=src python -m experiment_insight --database demo.db analyze checkout-copy
```

## Example decision output

```json
{
  "absolute_lift": 0.06,
  "relative_lift": 0.6,
  "p_value": 0.001,
  "significant": true,
  "recommendation": "Ship treatment: statistically significant positive lift."
}
```

Values above are illustrative. The CLI report includes participant counts, conversion rates, the complete confidence interval, and the actual calculated p-value.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Engineering decisions

- **SQLite before a hosted database:** keeps the project reproducible while preserving a real persistence boundary.
- **Participant-level storage:** makes the aggregate result auditable and creates a path toward segmentation.
- **Standard library statistics:** exposes the underlying math and avoids turning a core calculation into a black box.
- **Explicit recommendations:** translates statistical output into a product decision while distinguishing significant and inconclusive outcomes.

## Roadmap

- Segment analysis by device, geography, and acquisition channel.
- Guardrail metrics and sample-ratio-mismatch detection.
- Minimum detectable effect and sample-size planning.
- FastAPI endpoints and a small React results dashboard.
- Docker Compose configuration for PostgreSQL deployment.

