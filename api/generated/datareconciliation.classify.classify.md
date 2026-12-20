> Algebraic classification of the variables of A x = c. Constraint (incidence) matrix. Variable names (default x1... xn).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.classify.classify.html

# datareconciliation.classify.classify

datareconciliation.classify.classify(*A*, *measured*, *names=None*, *tol=1e-09*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/classify.html#classify)

Algebraic classification of the variables of `Ax=c`.

Parameters:

**A**[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) (`m`, `n`)

Constraint (incidence) matrix.

**measured**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)`mask` (n,) `or`[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``names`

The measured variables.

**names**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Variable names (default `x1...xn`).

Examples

```
>>> from datareconciliation.benchmarks import teaching_plant
>>> net, _ = teaching_plant()
>>> c = classify(net.incidence(), net.mask(["F1", "F4"]), net.stream_names)
>>> c["F7"], c["F2"], c["F1"]
('observable', 'unobservable', 'nonredundant')

```
