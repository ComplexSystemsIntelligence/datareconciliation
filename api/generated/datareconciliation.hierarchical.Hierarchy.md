> A tree given as {parent: [children]}; leaves are the bottom series. Series are ordered top-down, breadth first, which is also the order of the rows of the summing matrix.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.hierarchical.Hierarchy.html

# datareconciliation.hierarchical.Hierarchy

classdatareconciliation.hierarchical.Hierarchy(*tree*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/hierarchical.html#Hierarchy)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A tree given as `{parent:[children]}`; leaves are the bottom series.

Series are ordered top-down, breadth first, which is also the order of the rows of the summing matrix.

coherence_error(*Y*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/hierarchical.html#Hierarchy.coherence_error)

Largest absolute violation of the aggregation rules, per row of `Y`.

constraint_matrix()[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/hierarchical.html#Hierarchy.constraint_matrix)

One row per parent: parent minus the sum of its children = 0.
