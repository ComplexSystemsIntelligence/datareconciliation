<p align="center">
  <img src=".github/readme/cover.png" width="260" alt="Cover of Data Reconciliation and Soft Sensors">
</p>

# Data Reconciliation and Soft Sensors

**From balance equations to reliable machine learning in process operations**

An open textbook and a Python package by János Abonyi (University of Pannonia, HUN-REN-PE Complex
Systems Research Group). The book treats data reconciliation not as a one-off preprocessing step but
as a quality layer that accompanies a soft sensor through its whole life: from linear, nonlinear and
dynamic reconciliation, gross error detection and measurement network design, through data-driven,
reconciled and hybrid soft sensors, data fusion and the reconciliation of hierarchical model
predictions, to monitoring and the MLOps lifecycle of soft sensors.

| | |
|:--|:--|
| Read online | <https://complexsystemsintelligence.github.io/datareconciliation/book/> |
| PDF / EPUB | [PDF](https://complexsystemsintelligence.github.io/datareconciliation/book/data-reconciliation-and-soft-sensors.pdf) · [EPUB](https://complexsystemsintelligence.github.io/datareconciliation/book/data-reconciliation-and-soft-sensors.epub) |
| Notebooks | [`notebooks/`](notebooks) (one per chapter, runs in Google Colab) |
| Package | [`src/datareconciliation`](src/datareconciliation) |

## The Python package

```bash
pip install "datareconciliation @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation"
```

```python
import datareconciliation as dr
from datareconciliation.benchmarks import utility_network, make_measurements

net, x = utility_network()                                  # 9 units, 16 streams
y = make_measurements(x, 0.02, relative=True, seed=7).iloc[0]
res = dr.reconcile(net, y.to_dict(), sigma=(0.02 * x).to_dict())
print(res)                                                  # global test, dof
res.to_frame()                                              # reconciled values and uncertainties
```

| Module | Contents |
|:--|:--|
| `network`, `linear`, `nonlinear` | flowsheets, linear (Crowe projection) and nonlinear reconciliation, observability and redundancy, variance estimation |
| `gross`, `robust` | global, nodal, measurement and GLR tests, serial elimination, power analysis, M-estimators |
| `dynamic`, `steady` | Kalman and extended Kalman filters with constraints, input estimation, window reconciliation, steady-state detection |
| `design` | sensor network evaluation, enumeration, Pareto front, greedy and multi-regime design |
| `softsensor`, `fusion`, `hierarchical` | reconciling transformer, hybrid and conformal regressors, PCA constraints, data fusion levels, hierarchical reconciliation (MinT) |
| `monitor`, `lifecycle`, `report` | PCA monitoring, balance monitor, charts, signal checks, model registry, model cards, retraining rules, VDI 2048-style reports |
| `benchmarks`, `datasets` | utility network, recycle plant, CSTR, blending tank, polymer MFI process, spectra, positioning; Tennessee Eastman loader |

## Chapters

| Part | Chapters |
|:--|:--|
| I Foundations | 1 Why every measurement is wrong · 2 Process models as constraints |
| II Reconciliation | 3 Linear steady-state reconciliation · 4 Nonlinear reconciliation · 5 Dynamic reconciliation and state estimation · 6 Gross errors and robust estimation · 7 Designing the measurement network |
| III Soft sensors | 8 Data-driven soft sensors · 9 Reconciliation before and inside the soft sensor · 10 Hybrid and semi-mechanistic soft sensors · 11 Data fusion and synthetic data · 12 Reconciling predictions across a hierarchy |
| IV Operation | 13 Monitoring and diagnosis · 14 The lifecycle of a soft sensor · 15 Deployment in the plant |
| V Applications | 16 Case studies · 17 Open problems |
| Appendices | A Mathematical background · B The package · C Benchmarks · D Glossary |

## Repository layout

```
book/            Quarto book: chapters, appendices, TikZ figures (figures/tikz -> figures/gen), frozen results
notebooks/       one executed notebook per chapter, built by notebooks/_build.py
src/             the datareconciliation package
tests/           pytest suite
_shared/         series identity: LaTeX preamble, SCSS, filters, fonts, logos, references.bib
landing/         landing page of the website
build.sh         builds the website into _site/ (HTML, PDF, EPUB)
release.sh       builds and copies PDF and EPUB into release/
```

## Building

Requirements: Python 3.10+, Quarto 1.11+, TeX Live with XeLaTeX, poppler-utils and the fonts in
`_shared/fonts/ttf` installed.

```bash
pip install -e ".[dev]" && pip install -r requirements.txt
pytest                      # package tests
./build.sh                  # website, PDF and EPUB in _site/
python notebooks/_build.py  # regenerate and execute the notebooks
```

Chapter results are frozen in `book/_freeze`; delete a chapter's folder there to re-execute it.

## Licence and citation

Text and figures: [CC BY-NC-SA 4.0](LICENSE). Code (package, notebooks, scripts): [MIT](LICENSE-CODE).
Fonts: SIL Open Font License 1.1.

```bibtex
@book{abonyi2026datareconciliation,
  author    = {Abonyi, János},
  title     = {Data Reconciliation and Soft Sensors: From Balance Equations to Reliable Machine Learning in Process Operations},
  publisher = {University of Pannonia},
  address   = {Veszprém},
  year      = {2026},
  url       = {https://complexsystemsintelligence.github.io/datareconciliation/}
}
```

The work was supported by the OTKA 143482 project of the National Research, Development and
Innovation Fund of Hungary.
