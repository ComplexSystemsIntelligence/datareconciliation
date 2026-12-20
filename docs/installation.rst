Installation
============

``datareconciliation`` requires Python 3.10 or newer and depends on NumPy, SciPy,
pandas, scikit-learn, NetworkX and matplotlib.

Until the first release on PyPI, install from GitHub. The commit in the command
below is version 0.4.0, the code that the book and this documentation describe;
without it, pip installs the latest state of the main branch:

.. code-block:: bash

   pip install "datareconciliation @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@399b585dd690d51fcf38f197da7482ca436e8f53"

Optional extras
---------------

.. code-block:: bash

   pip install "datareconciliation[yaml] @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@399b585dd690d51fcf38f197da7482ca436e8f53"    # flowsheets from YAML files
   pip install "datareconciliation[mlflow] @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@399b585dd690d51fcf38f197da7482ca436e8f53"  # logging models to MLflow
   pip install "datareconciliation[dev] @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@399b585dd690d51fcf38f197da7482ca436e8f53"     # documentation, tests, ruff, build and twine

Large nonlinear and dynamic problems can be handed to IPOPT through Pyomo or
CasADi; the package itself uses SciPy and needs no external solver.

From the sources
----------------

.. code-block:: bash

   git clone https://github.com/ComplexSystemsIntelligence/datareconciliation
   cd datareconciliation
   git checkout 399b585dd690d51fcf38f197da7482ca436e8f53   # version 0.4.0
   pip install -e ".[test]"
   pytest
