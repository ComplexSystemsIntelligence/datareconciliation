> Connect a SoftSensorService to a Historian. Every poll() reads the input tags recorded since the last poll, passes them to the service (with the laboratory value when one is recorded at the same time stamp), and writes <name>…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.SoftSensorRuntime.html

# datareconciliation.softsensors.SoftSensorRuntime

classdatareconciliation.softsensors.SoftSensorRuntime(*service*, *historian*, *input_tags*, *lab_tag=None*, *name='softsensor'*, *validity=None*, *last=None*, *_labs=<factory>*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/deploy.html#SoftSensorRuntime)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Connect a [`SoftSensorService`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.SoftSensorService.html#datareconciliation.lifecycle.SoftSensorService) to a [`Historian`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.Historian.html#datareconciliation.softsensors.Historian).

Every `poll()` reads the input tags recorded since the last poll, passes them to the service (with the laboratory value when one is recorded at the same time stamp), and writes `<name>`, `<name>.lo`, `<name>.hi` and `<name>.valid` back. Laboratory values written later for samples already processed (the usual case: the result arrives hours after sampling) are attached to the original prediction with `SoftSensorService.attach_lab()`, once. `validity` is an optional callable returning False for an input outside the applicability domain (e.g. `ApplicabilityDomain.inside`).

## Examples using `datareconciliation.softsensors.SoftSensorRuntime`

!

[A complete case: from the flowsheet to a soft sensor in operation](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/19_deployment/plot_01_runtime.html)

A complete case: from the flowsheet to a soft sensor in operation
