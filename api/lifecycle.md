> Soft sensor lifecycle: versioned models, retraining rules, shadow operation. The module follows the CRISP-ML(Q) view of a machine learning application (business and data understanding, data preparation, modelling, evaluation…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/lifecycle.html

# Lifecycle

Soft sensor lifecycle: versioned models, retraining rules, shadow operation.

The module follows the CRISP-ML(Q) view of a machine learning application (business and data understanding, data preparation, modelling, evaluation, deployment, monitoring and maintenance) and the edge/cloud soft sensor framework of Hanzelik, Kummer and Abonyi (2022). It deliberately depends only on the standard library, NumPy, pandas and joblib; [`log_to_mlflow()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.log_to_mlflow.html#datareconciliation.lifecycle.log_to_mlflow) uses MLflow when it is installed.

The distinctive element is that *reconciliation statistics* take part in the maintenance decisions: a rising rate of balance violations means that the inputs of the soft sensor can no longer be trusted, which is a different situation (call the instrument technician) from a slowly growing bias between laboratory and prediction (retrain the model).

Model cards, registry and retraining policies.

## Classes

| [`ModelCard`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.ModelCard.html#datareconciliation.lifecycle.ModelCard)(name, version, target, inputs, ...) | What anyone needs to know before trusting a soft sensor version. |
|---|---|
| [`ModelRegistry`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.ModelRegistry.html#datareconciliation.lifecycle.ModelRegistry)(root) | A minimal file-based model registry (one folder per model name). |
| [`RetrainPolicy`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.RetrainPolicy.html#datareconciliation.lifecycle.RetrainPolicy)([max_violation_rate, ...]) | Rules that turn monitoring indicators into maintenance actions. |
| [`Decision`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.Decision.html#datareconciliation.lifecycle.Decision)(action, reasons, indicators[, codes]) | Outcome of a review. |
| [`SoftSensorService`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.SoftSensorService.html#datareconciliation.lifecycle.SoftSensorService)(model, reference_inputs, ...) | Online operation of a soft sensor: reconcile, predict, monitor, decide. |

## Functions

| [`data_fingerprint`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.data_fingerprint.html#datareconciliation.lifecycle.data_fingerprint)(df) | Short SHA-256 fingerprint of a data set (values, index and column names). |
|---|---|
| [`log_to_mlflow`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.log_to_mlflow.html#datareconciliation.lifecycle.log_to_mlflow)(model, card[, artifacts]) | Log a model version to MLflow if MLflow is installed; returns the run id. |

## Constants

| [`STAGES`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.STAGES.html#datareconciliation.lifecycle.STAGES) | Built-in immutable sequence. |
|---|---|
