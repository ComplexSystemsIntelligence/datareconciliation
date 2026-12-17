Installation
============

``datareconciliation`` requires Python 3.10 or newer and depends on NumPy, SciPy,
pandas, scikit-learn, NetworkX and matplotlib.

Until the first release on PyPI, install a tagged version from GitHub; the tag
pins the code that the book and this documentation describe:

.. code-block:: bash

   pip install "datareconciliation @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@v0.3.1"

Optional extras
---------------

.. code-block:: bash

   pip install "datareconciliation[yaml] @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@v0.3.1"    # flowsheets from YAML files
   pip install "datareconciliation[mlflow] @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@v0.3.1"  # logging models to MLflow
   pip install "datareconciliation[dev] @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@v0.3.1"     # documentation, tests, ruff, build and twine

Large nonlinear and dynamic problems can be handed to IPOPT through Pyomo or
CasADi; the package itself uses SciPy and needs no external solver.

From the sources
----------------

.. code-block:: bash

   git clone https://github.com/ComplexSystemsIntelligence/datareconciliation
   cd datareconciliation
   git checkout v0.3.1
   pip install -e ".[test]"
   pytest
