> Reconcile measurements against nonlinear equality constraints f(x) = 0. mass fractions between 0 and 1.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.nonlinear.reconcile_nonlinear.html

# datareconciliation.nonlinear.reconcile_nonlinear

datareconciliation.nonlinear.reconcile_nonlinear(*f*, *y*, *sigma*, *x0*, *measured=None*, *bounds=None*, *jac=None*, *names=None*, *method='SLSQP'*, *options=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/nonlinear.html#reconcile_nonlinear)

Reconcile measurements against nonlinear equality constraints `f(x)=0`.

Parameters:

**f**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable)`returning``the``vector``of``constraint` residuals.

**y**`measured``values``over`[`all`](https://docs.python.org/3/builtins/functions.html#all)`variables` (`nan``for``unmeasured``ones`).

**sigma**`standard``deviations``over`[`all`](https://docs.python.org/3/builtins/functions.html#all)`variables` or `covariance``of``measured` ones.

**x0**`starting``point``over`[`all`](https://docs.python.org/3/builtins/functions.html#all)`variables` (`unmeasured``ones``need``sensible``guesses`).

**bounds**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of``(low,high)``pairs`, e.g. non-negative `flows``and`

mass fractions between 0 and 1.
