> A flowsheet given by its streams. Mapping name -> (source, destination). Use "ENV" for the plant boundary. Optional explicit order of the internal units. By default the units are listed in order of first appearance.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.network.FlowNetwork.html

# datareconciliation.network.FlowNetwork

classdatareconciliation.network.FlowNetwork(*streams*, *units=None*, *layout=None*, *routes=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/network.html#FlowNetwork)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A flowsheet given by its streams.

Parameters:

**streams:**

Mapping `name->(source,destination)`. Use `"ENV"` for the plant boundary.

**units:**

Optional explicit order of the internal units. By default the units are listed in order of first appearance.

**layout:**

Optional coordinates `unit->(x,y)` of a flowsheet drawing. With a layout, [`plot_network()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_network.html#datareconciliation.plotting.plot_network) draws the plant with orthogonal lines in the arrangement of the P&I figures of the book.

**routes:**

Optional way points `stream->[(x,y),...]` of the line of a stream between its two ends (for recycles and other streams that should not take the default route). A feed starts and a product ends at its first and last way point.

Examples

```
>>> net = FlowNetwork({"F1": ("ENV", "M"), "F2": ("M", "ENV")})
>>> net.incidence()
array([[ 1., -1.]])

```

classmethodfrom_dict(*spec*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/network.html#FlowNetwork.from_dict)

Build from `{"streams":{name:[src,dst],...},"units":[...]}`.

graph()[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/network.html#FlowNetwork.graph)

The network as a `networkx` multigraph (stream names on the edges).

imbalance(*x*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/network.html#FlowNetwork.imbalance)

Balance residual of every unit for a full flow vector (or matrix of rows).

incidence()[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/network.html#FlowNetwork.incidence)

Incidence matrix (+1 for an inlet, -1 for an outlet of a unit).

index(*names*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/network.html#FlowNetwork.index)

Column indices of the given streams.

inlets(*unit*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/network.html#FlowNetwork.inlets)

Streams that enter a unit.

mask(*measured*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/network.html#FlowNetwork.mask)

Boolean mask over the streams, true where the stream is measured.

outlets(*unit*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/network.html#FlowNetwork.outlets)

Streams that leave a unit.
