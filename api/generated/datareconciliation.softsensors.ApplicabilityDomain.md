> PCA model of the training inputs with T^2, Q and their combined index. The combined index of Yue and Qin (2001), phi = T2 / T2_lim + Q / Q_lim, gives one number per sample;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ApplicabilityDomain.html

# datareconciliation.softsensors.ApplicabilityDomain

classdatareconciliation.softsensors.ApplicabilityDomain(*n_components=0.9*, *alpha=0.01*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/applicability.html#ApplicabilityDomain)

Bases: [`PCAMonitor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.PCAMonitor.html#datareconciliation.monitor.PCAMonitor)

PCA model of the training inputs with T^2, Q and their combined index.

The combined index of Yue and Qin (2001), `phi=T2/T2_lim+Q/Q_lim`, gives one number per sample; values above 2 mean that at least one of the two statistics is far outside its limit. `inside()` returns a boolean mask of samples within both limits.

coverage(*X*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/applicability.html#ApplicabilityDomain.coverage)

Share of samples inside the domain.

leverage(*X*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/applicability.html#ApplicabilityDomain.leverage)

Leverage `h=1/n+T2/(n-1)` of new samples (Hotelling scale).

## Examples using `datareconciliation.softsensors.ApplicabilityDomain`

!

[From a static regression to a dynamic soft sensor](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_03_models.html)

From a static regression to a dynamic soft sensor

!

[When not to trust a prediction: the applicability domain](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_03_domain.html)

When not to trust a prediction: the applicability domain

!

[A complete case: from the flowsheet to a soft sensor in operation](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/19_deployment/plot_01_runtime.html)

A complete case: from the flowsheet to a soft sensor in operation
