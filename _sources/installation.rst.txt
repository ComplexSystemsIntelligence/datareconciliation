Installation
============

``datareconciliation`` requires Python 3.10 or newer and depends on NumPy, SciPy,
pandas, scikit-learn, NetworkX and matplotlib.

Until the first release on PyPI, install from GitHub. The commit in the command
below is version 0.3.1, the code that the book and this documentation describe;
without it, pip installs the latest state of the main branch:

.. code-block:: bash

   pip install "datareconciliation @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@c9e401368cf76adca86975a8ce93e0e9d5d80d53"

Optional extras
---------------

.. code-block:: bash

   pip install "datareconciliation[yaml] @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@c9e401368cf76adca86975a8ce93e0e9d5d80d53"    # flowsheets from YAML files
   pip install "datareconciliation[mlflow] @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@c9e401368cf76adca86975a8ce93e0e9d5d80d53"  # logging models to MLflow
   pip install "datareconciliation[dev] @ git+https://github.com/ComplexSystemsIntelligence/datareconciliation@c9e401368cf76adca86975a8ce93e0e9d5d80d53"     # documentation, tests, ruff, build and twine

Large nonlinear and dynamic problems can be handed to IPOPT through Pyomo or
CasADi; the package itself uses SciPy and needs no external solver.

From the sources
----------------

.. code-block:: bash

   git clone https://github.com/ComplexSystemsIntelligence/datareconciliation
   cd datareconciliation
   git checkout c9e401368cf76adca86975a8ce93e0e9d5d80d53   # version 0.3.1
   pip install -e ".[test]"
   pytest
