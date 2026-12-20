> Online operation of a soft sensor: reconcile, predict, monitor, decide. model must implement predict; if it also has predict_interval (see ConformalRegressor) the intervals are recorded.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.SoftSensorService.html

# datareconciliation.lifecycle.SoftSensorService

classdatareconciliation.lifecycle.SoftSensorService(*model*, *reference_inputs*, *rmse_validation*, *policy=<factory>*, *reconciler=None*, *balance_check=None*, *model_version=None*, *log=<factory>*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/lifecycle.html#SoftSensorService)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Online operation of a soft sensor: reconcile, predict, monitor, decide.

`model` must implement `predict`; if it also has `predict_interval` (see [`ConformalRegressor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ConformalRegressor.html#datareconciliation.learning.ConformalRegressor)) the intervals are recorded. `reconciler` is any object with a `transform(X)` method (e.g. a fitted [`ReconcilingTransformer`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ReconcilingTransformer.html#datareconciliation.learning.ReconcilingTransformer)) and `balance_check(x)->bool` reports a balance violation for a raw sample.

attach_lab(*time*, *value*, *arrived=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/lifecycle.html#SoftSensorService.attach_lab)

Attach a laboratory value that arrives after its sample was predicted.

The value is matched to the prediction made for the sampling `time`; the original prediction and model version are kept, and `arrived` (the time the result became available) is recorded. Returns `False` if no prediction exists for that time or a value is already attached, so a repeated event is not counted twice.

observe(*x*, *lab=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/lifecycle.html#SoftSensorService.observe)

[`step()`] and keep the raw input for drift statistics.

step(*x*, *lab=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/lifecycle.html#SoftSensorService.step)

Predict for one sample; `lab` is the laboratory value of this sample in the units of the model target, when it is available.

## Examples using `datareconciliation.lifecycle.SoftSensorService`

!

[A complete case: from the flowsheet to a soft sensor in operation](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/19_deployment/plot_01_runtime.html)

A complete case: from the flowsheet to a soft sensor in operation
