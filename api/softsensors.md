> Soft sensors built on reconciled data. The subpackage collects what Part IV of the book needs beyond reconciliation itself: benchmark data sets, dynamic regressors, time-aware validation, hybrid structures, adaptive models, the…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/softsensors.html

# Soft sensors

Soft sensors built on reconciled data.

The subpackage collects what Part IV of the book needs beyond reconciliation itself: benchmark data sets, dynamic regressors, time-aware validation, hybrid structures, adaptive models, the applicability domain of a model, propagation of input uncertainty and the pieces that connect a model to the plant’s information systems.

```
>>> from datareconciliation.softsensors import lagged
>>> import pandas as pd
>>> list(lagged(pd.DataFrame({"u": [1.0, 2.0, 3.0]}), 1).columns)
['u[t]', 'u[t-1]']

```

Benchmark data (debutanizer, SRU, Tennessee Eastman), lagged regressors, time-aware validation, hybrid and adaptive models, the applicability domain, uncertainty propagation and deployment.

## Classes

| [`LagFeatures`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.LagFeatures.html#datareconciliation.softsensors.LagFeatures)([lags]) | scikit-learn transformer producing lagged inputs. |
|---|---|
| [`BlockedSplit`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.BlockedSplit.html#datareconciliation.softsensors.BlockedSplit)([n_splits, gap]) | K contiguous folds; the samples within `gap` of the test block are removed from the training set on both sides. |
| [`ForwardSplit`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ForwardSplit.html#datareconciliation.softsensors.ForwardSplit)([n_splits, gap, min_train]) | Expanding-window (forward-chaining) validation: train on everything before a block, test on the block, with a `gap` in between. |
| [`ParallelHybrid`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ParallelHybrid.html#datareconciliation.softsensors.ParallelHybrid)([first_principles, ...]) | `y=first_principles(X)+estimator(X)`. |
| [`SerialHybrid`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.SerialHybrid.html#datareconciliation.softsensors.SerialHybrid)([structure, inverse, ...]) | `y=structure(X,theta)` with `theta=estimator(X[:,inputs])`. |
| [`MovingWindowRegressor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.MovingWindowRegressor.html#datareconciliation.softsensors.MovingWindowRegressor)([estimator, window, ...]) | Refit `estimator` on the last `window` labelled samples after every `refit_every` new labels. |
| [`RecursivePLS`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.RecursivePLS.html#datareconciliation.softsensors.RecursivePLS)([n_components, forgetting]) | Exponentially weighted PLS with forgetting factor `forgetting`. |
| [`JustInTimeRegressor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.JustInTimeRegressor.html#datareconciliation.softsensors.JustInTimeRegressor)([estimator, k, ...]) | Local regression on the `k` nearest stored samples of every query. |
| [`ApplicabilityDomain`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ApplicabilityDomain.html#datareconciliation.softsensors.ApplicabilityDomain)([n_components, alpha]) | PCA model of the training inputs with T^2, Q and their combined index. |
| [`Historian`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.Historian.html#datareconciliation.softsensors.Historian)() | Time-stamped values of named tags, kept in memory. |
| [`SoftSensorRuntime`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.SoftSensorRuntime.html#datareconciliation.softsensors.SoftSensorRuntime)(service, historian, input_tags) | Connect a [`SoftSensorService`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.SoftSensorService.html#datareconciliation.lifecycle.SoftSensorService) to a [`Historian`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.Historian.html#datareconciliation.softsensors.Historian). |
| [`ShadowDeployment`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ShadowDeployment.html#datareconciliation.softsensors.ShadowDeployment)(champion, challenger[, records]) | Champion and challenger on the same inputs; only the champion's prediction is used. |

## Functions

| [`load_debutanizer`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_debutanizer.html#datareconciliation.softsensors.load_debutanizer)() | Debutanizer column: inputs `u1`. |
|---|---|
| [`load_sru`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_sru.html#datareconciliation.softsensors.load_sru)() | Sulphur recovery unit: inputs `u1` . |
| [`load_tep`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_tep.html#datareconciliation.softsensors.load_tep)([fault, part]) | Tennessee Eastman data of Braatz et al. for one fault (0 = normal). |
| [`data_home`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.data_home.html#datareconciliation.softsensors.data_home)() | Folder of the cached data sets. |
| [`lagged`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.lagged.html#datareconciliation.softsensors.lagged)(X[, lags, dropna]) | Columns `name[t-k]` for every input and lag. |
| [`cross_correlation_delay`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.cross_correlation_delay.html#datareconciliation.softsensors.cross_correlation_delay)(x, y[, max_lag]) | Delay (in samples) at which `x` best explains `y`. |
| [`vip_scores`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.vip_scores.html#datareconciliation.softsensors.vip_scores)(pls) | Variable importance in projection of a fitted [`sklearn.cross_decomposition.PLSRegression`](https://scikit-learn.org/stable/modules/generated/sklearn.cross_decomposition.PLSRegression.html#sklearn.cross_decomposition.PLSRegression) (one output). |
| [`chronological_split`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.chronological_split.html#datareconciliation.softsensors.chronological_split)(n[, train, validation, gap]) | Index arrays for a train / (validation) / test split in time order, with `gap` samples discarded between consecutive parts. |
| [`regression_metrics`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(y_true, y_pred) | RMSE, MAE, coefficient of determination and maximum absolute error. |
| [`evaluate`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.evaluate.html#datareconciliation.softsensors.evaluate)(models, X, y, train_idx, test_idx) | Fit every model on the training indices and score it on the test indices. |
| [`mixing_filter`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.mixing_filter.html#datareconciliation.softsensors.mixing_filter)(Z, tau, dt[, z0]) | Pass every column of `Z` through a well-mixed vessel with residence time `tau`. |
| [`kernel_pls`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.kernel_pls.html#datareconciliation.softsensors.kernel_pls)(XtX, Xty, n_components) | PLS regression coefficients from the cross-product matrices of centred (and scaled) data, one output (improved kernel algorithm of Dayal and MacGregor, 1997). |
| [`model_jacobian`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.model_jacobian.html#datareconciliation.softsensors.model_jacobian)(predict, x[, rel_step]) | Central-difference gradient of a scalar prediction with respect to the inputs. |
| [`propagate`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.propagate.html#datareconciliation.softsensors.propagate)(predict, x, cov[, n_mc, seed]) | Standard uncertainty of `predict(x)` caused by input errors with covariance `cov`. |
| [`opcua_write`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.opcua_write.html#datareconciliation.softsensors.opcua_write)(endpoint, values) | Write `{node_id:value}` to an OPC UA server and report each write, e.g. `opcua_write("opc.tcp://host:4840",{"ns=2;s=QI101.PV":0.183,"ns=2;s=QI101.VALID":True})`. |

## Constants

| [`TEP_FAULTS`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.TEP_FAULTS.html#datareconciliation.softsensors.TEP_FAULTS) |  |
|---|---|
| [`TEP_VARIABLES`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.TEP_VARIABLES.html#datareconciliation.softsensors.TEP_VARIABLES) | Built-in mutable sequence. |
