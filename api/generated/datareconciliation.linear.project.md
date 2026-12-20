> Crowe’s projection: eliminate the unmeasured variables.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.project.html

# datareconciliation.linear.project

datareconciliation.linear.project(*A*, *measured*, *b=None*, *tol=1e-09*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/linear.html#project)

Crowe’s projection: eliminate the unmeasured variables.

Parameters:

**A**(`n_constraints`, `n_variables`) `constraint` matrix.

**measured**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)`mask``over``the` variables.

**b**`optional``constant``vector``of``the``constraints``Ax+b=0`.
