> datareconciliation requires Python 3.10 or newer and depends on NumPy, SciPy, pandas, scikit-learn, NetworkX and matplotlib. The package is on PyPI (https://pypi.org/project/datareconciliation/);

Source: https://complexsystemsintelligence.github.io/datareconciliation/installation.html

# Installation

`datareconciliation` requires Python 3.10 or newer and depends on NumPy, SciPy, pandas, scikit-learn, NetworkX and matplotlib.

```bash
pip install datareconciliation

```

The package is on PyPI ([https://pypi.org/project/datareconciliation/](https://pypi.org/project/datareconciliation/)); every release is archived on Zenodo under the DOI [10.5281/zenodo.25445522](https://doi.org/10.5281/zenodo.25445522).

## Optional extras

```bash
pip install "datareconciliation[yaml]"     # flowsheets from YAML files
pip install "datareconciliation[mlflow]"   # logging models to MLflow
pip install "datareconciliation[dev]"      # documentation, tests, ruff, build and twine

```

In Google Colab, `%pipinstall-qdatareconciliation` in the first cell is enough.

Large nonlinear and dynamic problems can be handed to IPOPT through Pyomo or CasADi; the package itself uses SciPy and needs no external solver.

## From the sources

```bash
git clone https://github.com/ComplexSystemsIntelligence/datareconciliation
cd datareconciliation
pip install -e ".[test]"
pytest

```
