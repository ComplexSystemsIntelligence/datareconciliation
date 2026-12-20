> Rules that turn monitoring indicators into maintenance actions. the recent window above which the inputs are not trusted. max_lab_bias: allowed |mean(lab - prediction)| in units of the validation RMSE.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.RetrainPolicy.html

# datareconciliation.lifecycle.RetrainPolicy

classdatareconciliation.lifecycle.RetrainPolicy(*max_violation_rate=0.2*, *max_lab_bias=1.0*, *max_psi=None*, *max_out_of_range=0.2*, *min_coverage=0.8*, *min_lab_samples=8*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/lifecycle.html#RetrainPolicy)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Rules that turn monitoring indicators into maintenance actions.

## Parameters (defaults are starting points, to be tuned per application)

max_violation_rateshare of samples failing the global balance test in

the recent window above which the inputs are not trusted.

max_lab_bias : allowed [|mean(lab - prediction)|] in units of the validation RMSE. max_psi : population stability index of any input above which the inputs

have drifted out of the training distribution.

min_coverageempirical coverage of the prediction intervals below which

the model is considered miscalibrated.

max_out_of_rangeshare of recent samples with at least one input outside

the range seen in training (with a 5 % margin).

max_psioptional limit of the population stability index of the inputs.

Off by default: with grade changes the input distribution shifts by design, so the PSI is informative only for continuous processes.

## Examples using `datareconciliation.lifecycle.RetrainPolicy`

!

[Instruments first: a maintenance policy for a model in operation](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/13_operation/plot_02_policy.html)

Instruments first: a maintenance policy for a model in operation

!

[Retraining under control: policy, registry and shadow operation](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_03_lifecycle.html)

Retraining under control: policy, registry and shadow operation

!

[A complete case: from the flowsheet to a soft sensor in operation](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/19_deployment/plot_01_runtime.html)

A complete case: from the flowsheet to a soft sensor in operation
