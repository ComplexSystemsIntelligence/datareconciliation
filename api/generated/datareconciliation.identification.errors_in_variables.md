> Errors-in-variables estimation of theta in f(x, theta) = 0.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.identification.errors_in_variables.html

# datareconciliation.identification.errors_in_variables

datareconciliation.identification.errors_in_variables(*f*, *Y*, *sigma*, *theta0*, *measured=None*, *solver='linearisation'*, *bounds=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/identification.html#errors_in_variables)

Errors-in-variables estimation of `theta` in `f(x,theta)=0`.

Parameters:

**f**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable)`f(x,theta)``returning``the``constraint``residuals``of``one` sample.

**Y**[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) (`N`, `n`) `of``measurements` (`nan``for``unmeasured``variables`).

**sigma**`standard``deviations``of``the``measurements` (`vector``over``the``variables`).

**theta0**`starting``values``of``the` parameters.

**The standard deviations of the parameters come from the curvature of the**

**profile objective (twice the inverse Hessian, since the objective is a sum**

**of squared standardised residuals).**
