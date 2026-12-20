> Successive linearisation (Knepper and Gorman, 1980). Each iteration linearises f at the current estimate and solves the linear problem in closed form (Crowe projection). Simple and fast, but without bounds.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.nonlinear.successive_linearization.html

# datareconciliation.nonlinear.successive_linearization

datareconciliation.nonlinear.successive_linearization(*f*, *y*, *sigma*, *x0*, *measured=None*, *jac=None*, *names=None*, *max_iter=50*, *tol=1e-10*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/nonlinear.html#successive_linearization)

Successive linearisation (Knepper and Gorman, 1980).

Each iteration linearises `f` at the current estimate and solves the linear problem in closed form (Crowe projection). Simple and fast, but without bounds.
