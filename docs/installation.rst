Installation
============

``datareconciliation`` requires Python 3.10 or newer and depends on NumPy, SciPy,
pandas, scikit-learn, NetworkX and matplotlib.

.. code-block:: bash

   pip install datareconciliation

Optional extras
---------------

.. code-block:: bash

   pip install "datareconciliation[yaml]"    # flowsheets from YAML files
   pip install "datareconciliation[mlflow]"  # logging models to MLflow
   pip install "datareconciliation[dev]"     # documentation, tests, ruff, build and twine

Large nonlinear and dynamic problems can be handed to IPOPT through Pyomo or
CasADi; the package itself uses SciPy and needs no external solver.

From the sources
----------------

.. code-block:: bash

   git clone https://github.com/ComplexSystemsIntelligence/datareconciliation
   cd datareconciliation
   pip install -e ".[dev]"
   pytest
