# MaterialIQ Experimental ML Baseline Engine

This addition introduces a first, isolated forecasting layer without changing the existing Flask routes or database schema.

## Included

- `ml/data_preparation.py`: loads historical prices, optionally excludes sample records, aggregates multiple supplier quotations to a daily material-level median, and tracks data provenance.
- `ml/baseline_models.py`: naive, moving-average, and linear-trend forecasting baselines.
- `ml/evaluation.py`: chronological holdout evaluation with MAE, RMSE, and MAPE.
- `ml/forecast_engine.py`: prepares one material series, evaluates baselines when enough observations exist, and generates future forecasts.
- `test_ml_engine.py`: unit tests for data preparation, algorithms, metrics, and sample-data warnings.
- `ml_demo.py`: command-line demonstration against the project's `materialiq.db`.

## Run tests

```bash
python -m unittest test_ml_engine.py -v
```

## Run a demo

```bash
python ml_demo.py --material-id 17 --days 30
```

Use `--verified-only` to exclude sample records. Use `--supplier-id 1` to create a supplier-specific series.

## Important data and interpretation rules

1. The current supplied database has demonstration/sample price records only. The engine marks those results as demonstration forecasts.
2. When no supplier is selected, multiple quotations for the same material/date are combined using the median. This is an indicative material-level reference series, not a supplier-specific forecast.
3. A chronological holdout is used: earlier observations train the model and the latest observations test it. The default evaluation holds out two observations and requires at least five dated observations.
4. Small datasets and two-point test sets cannot establish reliable real-world predictive accuracy. Metrics are experimental and should not be presented as proof of production performance.
5. No database schema or existing Flask route has been changed in this stage. Flask integration is a separate next step.
