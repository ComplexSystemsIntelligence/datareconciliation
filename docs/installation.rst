Installation
============

``datareconciliation`` requires Python 3.10 or newer and depends on NumPy, SciPy,
pandas, scikit-learn, NetworkX and matplotlib.

.. code-block:: bash

   pip install datareconciliation

The package is on PyPI (https://pypi.org/project/datareconciliation/); every release is archived
on Zenodo under the DOI `10.5281/zenodo.25445522 <https://doi.org/10.5281/zenodo.25445522>`_.

Optional extras
---------------

.. code-block:: bash

   pip install "datareconciliation[yaml]"     # flowsheets from YAML files
   pip install "datareconciliation[mlflow]"   # logging models to MLflow
   pip install "datareconciliation[dev]"      # documentation, tests, ruff, build and twine

In Google Colab, ``%pip install -q datareconciliation`` in the first cell is enough.

Large nonlinear and dynamic problems can be handed to IPOPT through Pyomo or
CasADi; the package itself uses SciPy and needs no external solver.

From the sources
----------------

.. code-block:: bash

   git clone https://github.com/ComplexSystemsIntelligence/datareconciliation
   cd datareconciliation
   pip install -e ".[test]"
   pytest
