datareconciliation: where models meet measurements
===================================================

.. image:: _static/banner.png
   :alt: datareconciliation
   :class: fc-banner

**datareconciliation** makes measurements and models agree. It adjusts redundant
measurements so that they satisfy the laws a system obeys, estimates the quantities
that are not measured, tells how precise the results are, and finds the
instruments and the model equations that cannot be trusted. It covers linear,
nonlinear, dynamic and hierarchical reconciliation, gross-error tests and robust
estimation, observability and redundancy, the design of measurement networks,
parameter estimation with reconciled data (errors in variables), learning
constraints and models from data, Bayesian reconciliation, and the monitoring of
reconciliation in operation.

.. code-block:: python

   import datareconciliation as dr
   from datareconciliation.benchmarks import teaching_plant

   net, x = teaching_plant()
   res = dr.reconcile(net, {"F1": 99.0, "F2": 179.6, "F3": 184.2, "F4": 92.8, "F6": 80.0},
                      {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6})
   print(res.to_frame())
   print(dr.global_test(res))

Install it from PyPI with ``pip install datareconciliation``; cite it with the DOI
`10.5281/zenodo.25445522 <https://doi.org/10.5281/zenodo.25445522>`_ (see :doc:`citing`). The package is the
companion of the open book *Data Reconciliation in Python: Where models meet
measurements*. The :doc:`example gallery <auto_examples/index>`
reproduces every computed figure of the :doc:`book <book>`.

.. toctree::
   :maxdepth: 1
   :hidden:

   installation
   auto_examples/index
   api/index
   book
   choosing
   citing
   changelog

.. grid:: 1 2 2 3
   :gutter: 2

   .. grid-item-card:: Installation
      :link: installation
      :link-type: doc

      ``pip install datareconciliation``

   .. grid-item-card:: Example gallery
      :link: auto_examples/index
      :link-type: doc

      Runnable examples on the benchmark processes of the book, as notebooks in Colab.

   .. grid-item-card:: API reference
      :link: api/index
      :link-type: doc

      From the flow network to the Bayesian posterior.

   .. grid-item-card:: The book
      :link: book
      :link-type: doc

      *Data Reconciliation in Python* (CC BY-NC-SA 4.0): web, PDF and EPUB.

   .. grid-item-card:: Citing
      :link: citing
      :link-type: doc

      The toolbox and the original publications.

   .. grid-item-card:: Changelog
      :link: changelog
      :link-type: doc

      What is new in each version.
