# Title page

> Open book · version 0.4 · December 2026 Where models meet measurements János Abonyi · University of Pannonia, Veszprém Every measurement is wrong, and every model is incomplete.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/

![Cover of Data Reconciliation in Python](https://complexsystemsintelligence.github.io/datareconciliation/book/cover.png)

Open book · version 0.4 · December 2026

# Data Reconciliation in Python

Where models meet measurements

János Abonyi · University of Pannonia, Veszprém

Every measurement is wrong, and every model is incomplete. Where the two meet — in a process plant, a power grid, a positioning system, a material-flow account or a hierarchy of forecasts — they disagree, and the disagreement is information. This book shows how data reconciliation uses it: adjusting redundant measurements to the laws of the system, estimating what is not measured, telling how precise the results are, finding the instruments and model equations that cannot be trusted, and connecting all this with parameter estimation, learning from data and operation — each with the `datareconciliation` Python package. Every figure of a computed result comes from an example script that runs as a Jupyter notebook.

[Start reading](https://complexsystemsintelligence.github.io/datareconciliation/book/01-where-models-meet-measurements.html)[PDF](https://complexsystemsintelligence.github.io/datareconciliation/datareconciliation-book.pdf)[EPUB](https://complexsystemsintelligence.github.io/datareconciliation/datareconciliation-book.epub)[Software documentation](https://complexsystemsintelligence.github.io/datareconciliation/)

## Contents

1. [Preface](https://complexsystemsintelligence.github.io/datareconciliation/book/preface.html)
2. [1Where models meet measurements](https://complexsystemsintelligence.github.io/datareconciliation/book/01-where-models-meet-measurements.html)
3. [2Measurements, errors and the assumptions behind reconciliation](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html)
4. [3From flowsheet to equations: process models as graphs](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html)
5. [4Linear reconciliation](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html)
6. [5Nonlinear reconciliation](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html)
7. [6When the assumptions fail: gross errors, non-Gaussian errors and model errors](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html)
8. [7Dynamic reconciliation](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html)
9. [8Hierarchical and multi-scale reconciliation](https://complexsystemsintelligence.github.io/datareconciliation/book/08-hierarchical-and-multi-scale-reconciliation.html)
10. [9Designing measurement networks](https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html)
11. [10Reconciliation and parameter estimation](https://complexsystemsintelligence.github.io/datareconciliation/book/10-reconciliation-and-parameter-estimation.html)
12. [11Learning models and constraints from reconciled data](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html)
13. [12Bayesian and learning-based reconciliation](https://complexsystemsintelligence.github.io/datareconciliation/book/12-bayesian-and-learning-based-reconciliation.html)
14. [13Reconciliation in operation](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html)
15. [14Data-driven soft sensors](https://complexsystemsintelligence.github.io/datareconciliation/book/14-data-driven-soft-sensors.html)
16. [15Reconciliation before and beside the soft sensor](https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html)
17. [16Hybrid soft sensors](https://complexsystemsintelligence.github.io/datareconciliation/book/16-hybrid-soft-sensors.html)
18. [17Monitoring, diagnosis and the applicability domain](https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html)
19. [18Adaptive soft sensors and their lifecycle](https://complexsystemsintelligence.github.io/datareconciliation/book/18-adaptive-soft-sensors-and-their.html)
20. [19Deployment and a complete case](https://complexsystemsintelligence.github.io/datareconciliation/book/19-deployment-and-a-complete-case.html)
21. [AMathematical background](https://complexsystemsintelligence.github.io/datareconciliation/book/a-mathematical-background.html)
22. [BAPI reference](https://complexsystemsintelligence.github.io/datareconciliation/book/b-api-reference.html)
23. [CThe example gallery](https://complexsystemsintelligence.github.io/datareconciliation/book/c-the-example-gallery.html)
24. [How to read this book](https://complexsystemsintelligence.github.io/datareconciliation/book/how-to-read-this-book.html)

© 2026 János Abonyi. This book is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0,[https://creativecommons.org/licenses/by-nc-sa/4.0/](https://creativecommons.org/licenses/by-nc-sa/4.0/)). The datareconciliation software described in the book is released under the MIT License.

Software: [https://github.com/ComplexSystemsIntelligence/datareconciliation](https://github.com/ComplexSystemsIntelligence/datareconciliation)
Documentation: [https://complexsystemsintelligence.github.io/datareconciliation](https://complexsystemsintelligence.github.io/datareconciliation)
Installation: pip install datareconciliation

The research summarized in this book was supported by the National Research, Development and Innovation Office of Hungary (NKFIH) through project OTKA 143482.

This web edition is generated from the same LaTeX source as the PDF edition; equations, figures, and numbering follow the PDF. Every figure that shows a computed result was produced by an example script of the package.
