> Champion and challenger on the same inputs; only the champion’s prediction is used.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ShadowDeployment.html

# datareconciliation.softsensors.ShadowDeployment

classdatareconciliation.softsensors.ShadowDeployment(*champion*, *challenger*, *records=<factory>*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/deploy.html#ShadowDeployment)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Champion and challenger on the same inputs; only the champion’s prediction is used. `verdict()` compares their errors on the samples with laboratory values by a paired test on the squared errors (the Diebold–Mariano idea without autocorrelation correction; use labelled samples that are far enough apart).

## Examples using `datareconciliation.softsensors.ShadowDeployment`

!

[Retraining under control: policy, registry and shadow operation](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_03_lifecycle.html)

Retraining under control: policy, registry and shadow operation
