<p align="center">
  <img src=".github/readme/cover.png" width="240" alt="Cover of Data Reconciliation in Python">
</p>

# Data Reconciliation in Python

[![PyPI](https://img.shields.io/pypi/v/datareconciliation.svg)](https://pypi.org/project/datareconciliation/) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25445522.svg)](https://doi.org/10.5281/zenodo.25445522)

**Where models meet measurements**

How does datareconciliation compare with other packages for data reconciliation? See [choosing a package](https://complexsystemsintelligence.github.io/datareconciliation/choosing.html).

An open book and a Python package by János Abonyi (University of Pannonia, HUN-REN-PE Complex
Systems Research Group, [abonyilab.com](https://www.abonyilab.com)). Every measurement is wrong
and every model is incomplete; where the two meet they disagree, and the disagreement is
information. Data reconciliation adjusts redundant measurements to the laws of the system,
estimates what is not measured, tells how precise the results are, and points at the instruments
and model equations that cannot be trusted. The book develops the method from the error model and
the graph of a flowsheet to linear, nonlinear, dynamic and hierarchical reconciliation, gross-error
detection, robust and Bayesian estimation and the design of measurement networks, and connects it
with parameter estimation, learning from data and operation. Its fourth part builds soft sensors
on reconciled data: data-driven and hybrid inferential models, monitoring and the applicability
domain, adaptation, versioned lifecycles and deployment, on the debutanizer, sulphur recovery unit
and Tennessee Eastman benchmarks.

| | |
|:--|:--|
| Documentation and example gallery | <https://complexsystemsintelligence.github.io/datareconciliation/> |
| The book: web edition | <https://complexsystemsintelligence.github.io/datareconciliation/book/> |
| The book: PDF / EPUB | [PDF](https://complexsystemsintelligence.github.io/datareconciliation/datareconciliation-book.pdf) · [EPUB](https://complexsystemsintelligence.github.io/datareconciliation/datareconciliation-book.epub) |
| All textbooks of the series | <https://complexsystemsintelligence.github.io/#textbooks> |

## Install

```bash
pip install datareconciliation
```

Every release is archived on Zenodo: DOI [10.5281/zenodo.25445522](https://doi.org/10.5281/zenodo.25445522).

## A first session

```python
import datareconciliation as dr
from datareconciliation.benchmarks import teaching_plant

net, x = teaching_plant()                    # mixer, reactor, separator, splitter; 7 streams
y = {"F1": 99.0, "F2": 179.6, "F3": 184.2, "F4": 92.8, "F6": 80.0}
sigma = {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6}
res = dr.reconcile(net, y, sigma)            # F5 and F7 are not measured
print(res.to_frame())                        # reconciled values, standard deviations, classes
print(dr.global_test(res))                   # is the disagreement larger than the meters explain?
print(dr.classify(net.incidence(), list(y), net.stream_names).to_dict())
```

<p align="center"><img src=".github/readme/steam.png" width="640" alt="The steam network of the book, classified"></p>

## What is inside

| Module | Contents |
|:--|:--|
| `network`, `classify` | flowsheets as graphs, incidence matrices, observability and redundancy (algebraic and graph rules), equivalent sets |
| `linear`, `nonlinear`, `thermo` | weighted least squares with linear, bilinear and nonlinear constraints, bounds, model-error covariance, SQP and successive linearisation, phase equilibrium and enthalpy constraints |
| `gross`, `robust` | global, nodal, measurement and GLR tests, serial elimination, power; Huber, Cauchy, Tukey estimators |
| `dynamic`, `steady` | steady-state detection, Kalman filters with constraints, EKF, moving-horizon estimation |
| `hierarchical` | hierarchies across structure and time, WLS/MinT reconciliation of measurements and predictions |
| `design` | evaluation, enumeration, Pareto fronts, forward and backward greedy sensor placement, operating regimes |
| `identification`, `learning`, `bayes` | errors-in-variables parameter estimation, iterative PCA, reconciled training data, constraint projection of predictions, Bayesian posteriors |
| `monitor`, `lifecycle` | balance monitors, CUSUM/EWMA, retraining policies, model cards and registry |
| `softsensors` | debutanizer, SRU and Tennessee Eastman loaders; lagged regressors, time-aware validation; serial and parallel hybrids; recursive PLS, moving-window and just-in-time models; applicability domain; uncertainty propagation; historian replay, runtime, shadow deployment, OPC UA |
| `benchmarks` | teaching plant, steam network, heat exchanger, CSTR, positioning, polymerisation reactor with grade changes |

## The book

Part I, Foundations: 1 Where models meet measurements · 2 Measurements, errors and assumptions ·
3 From flowsheet to equations. Part II, Reconciliation: 4 Linear · 5 Nonlinear · 6 Gross errors,
non-Gaussian errors and model errors · 7 Dynamic · 8 Hierarchical and multi-scale · 9 Designing
measurement networks. Part III, Reconciliation and modelling: 10 Parameter estimation · 11 Learning
models and constraints · 12 Bayesian and learning-based reconciliation · 13 Operation. Part IV,
Soft sensors built on reconciled data: 14 Data-driven soft sensors · 15 Reconciliation before and
beside the soft sensor · 16 Hybrid soft sensors · 17 Monitoring, diagnosis and the applicability
domain · 18 Adaptive soft sensors and their lifecycle · 19 Deployment and a complete case.

Every computed figure of the book is produced by a script in [`examples/`](examples) (a
sphinx-gallery collection, runnable in Colab); the LaTeX sources are in [`book/`](book).

## Build

```bash
pip install -e ".[dev,book]"
pytest                                       # tests
python docs/build_api_pages.py && sphinx-build -b html docs docs/_build/html   # documentation
book/build.sh                                # PDF (needs TeX Live with raleway, plex, libertinus, biber)
python book/epub/make_epub.py; python book/web/make_web.py                     # EPUB and web edition
```

## License

The book is licensed under [CC BY-NC-SA 4.0](LICENSE); the software under the [MIT License](LICENSE-CODE).
The research was supported by the National Research, Development and Innovation Office of Hungary
(NKFIH) through project OTKA 143482.

## Citation

```bibtex
@book{abonyi2026datareconciliation,
  author    = {Abonyi, János},
  title     = {Data Reconciliation in Python: Where Models Meet Measurements},
  publisher = {University of Pannonia},
  address   = {Veszprém},
  year      = {2026},
  url       = {https://complexsystemsintelligence.github.io/datareconciliation/}
}
```
