> Data reconciliation in Python: where models meet measurements

Source: https://complexsystemsintelligence.github.io/datareconciliation/

# datareconciliation: where models meet measurements

![datareconciliation](https://complexsystemsintelligence.github.io/datareconciliation/_images/banner.png)

**datareconciliation** makes measurements and models agree. It adjusts redundant measurements so that they satisfy the laws a system obeys, estimates the quantities that are not measured, tells how precise the results are, and finds the instruments and the model equations that cannot be trusted. It covers linear, nonlinear, dynamic and hierarchical reconciliation, gross-error tests and robust estimation, observability and redundancy, the design of measurement networks, parameter estimation with reconciled data (errors in variables), learning constraints and models from data, Bayesian reconciliation, and the monitoring of reconciliation in operation.

```python
import datareconciliation as dr
from datareconciliation.benchmarks import teaching_plant

net, x = teaching_plant()
res = dr.reconcile(net, {"F1": 99.0, "F2": 179.6, "F3": 184.2, "F4": 92.8, "F6": 80.0},
                   {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6})
print(res.to_frame())
print(dr.global_test(res))

```

Install it from PyPI with `pipinstalldatareconciliation`; cite it with the DOI [10.5281/zenodo.25445522](https://doi.org/10.5281/zenodo.25445522) (see [Citing](https://complexsystemsintelligence.github.io/datareconciliation/citing.html)). The package is the companion of the open book *Data Reconciliation in Python: Where models meet measurements*. The [example gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/index.html) reproduces every computed figure of the [book](https://complexsystemsintelligence.github.io/datareconciliation/book.html).

Installation

`pipinstalldatareconciliation`

[Installation](https://complexsystemsintelligence.github.io/datareconciliation/installation.html)

Example gallery

Runnable examples on the benchmark processes of the book, as notebooks in Colab.

[Example gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/index.html)

API reference

From the flow network to the Bayesian posterior.

[API reference](https://complexsystemsintelligence.github.io/datareconciliation/api/index.html)

The book

*Data Reconciliation in Python* (CC BY-NC-SA 4.0): web, PDF and EPUB.

[The book](https://complexsystemsintelligence.github.io/datareconciliation/book.html)

Citing

The toolbox and the original publications.

[Citing](https://complexsystemsintelligence.github.io/datareconciliation/citing.html)

Changelog

What is new in each version.

[Changelog](https://complexsystemsintelligence.github.io/datareconciliation/changelog.html)
