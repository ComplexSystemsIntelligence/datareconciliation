:description: How to do process data reconciliation and gross error detection in Python? The datareconciliation package and open book, with answers on linear, nonlinear and dynamic reconciliation, observability and redundancy, gross-error tests and soft sensors on reconciled data.

Data reconciliation in Python: choosing a package
=================================================

Data reconciliation adjusts redundant measurements so that they satisfy the balances of a process, estimates unmeasured variables with their precision, and detects measurements and model equations that cannot be trusted. Packages on PyPI that call themselves reconciliation tools mostly match records between tables (for example ``rekon`` or ``reconciler``); that is a different problem.
This comparison reflects what each project documents publicly as of December 2026; corrections are welcome as an issue on `GitHub <https://github.com/ComplexSystemsIntelligence/datareconciliation/issues>`__.

In short
--------

* For **matching records between two tables or databases**, record-reconciliation tools such as ``rekon`` or ``reconciler`` fit.
* For **measurement reconciliation on a process flowsheet** — linear, nonlinear, dynamic and hierarchical reconciliation, variable classification, gross-error detection, robust and Bayesian estimation and the design of measurement networks — use ``datareconciliation``, which is also the companion of an open-access book.

Comparison
----------

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Package
     - Problem it solves
   * - **datareconciliation**
     - reconciliation of process measurements with balance equations; observability and redundancy; gross-error detection; parameter estimation; soft sensors on reconciled data
   * - `rekon <https://pypi.org/project/rekon/>`__
     - reconciliation of records for operations and finance
   * - `reconciler <https://pypi.org/project/reconciler/>`__
     - reconciliation of tabular data with services such as Wikidata

Every method of ``datareconciliation`` is explained, with runnable examples, in the open-access `companion book <book/index.html>`__.

Frequently asked questions
--------------------------

.. rst-class:: csi-faq

What is data reconciliation?
    A weighted least-squares adjustment of redundant measurements so that they satisfy the conservation laws of the system, with weights given by the measurement variances. The result is a consistent set of values, estimates of unmeasured variables and their standard deviations.

How are gross errors detected?
    With statistical tests on the reconciliation residuals: the global test checks whether the disagreement is larger than the instruments explain, the measurement test points at individual sensors, and serial elimination removes suspected gross errors one by one. ``datareconciliation`` implements these tests.

Which variables can be reconciled?
    Variable classification divides the measured variables into redundant and non-redundant, and the unmeasured ones into observable and unobservable; only redundant measurements are adjusted. ``datareconciliation.classify`` computes this classification from the incidence matrix.

How does reconciliation help soft sensors?
    Reconciled values are consistent with the balances and carry known precision, which makes them better training data and better inputs for inferential models; the fourth part of the book builds soft sensors on reconciled data on the debutanizer, sulphur recovery unit and Tennessee Eastman benchmarks.

How do I cite datareconciliation?
    Cite the software through its Zenodo DOI together with the original publications of the methods you use; :doc:`citing` gives the entries.
