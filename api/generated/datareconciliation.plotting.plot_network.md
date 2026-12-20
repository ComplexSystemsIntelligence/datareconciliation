> Draw a FlowNetwork as a flowsheet. Network with a layout (unit coordinates) and optional routes. Value to print under the name of every stream. Measured streams; each gets an FI instrument bubble.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_network.html

# datareconciliation.plotting.plot_network

datareconciliation.plotting.plot_network(*net*, *values=None*, *ax=None*, *fmt='{:.1f}'*, *measured=None*, *classes=None*, *highlight=()*, *box=(0.95,0.62)*, *label_streams=True*, *units_label=None*, *fontsize=8*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/plotting.html#plot_network)

Draw a [`FlowNetwork`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.network.FlowNetwork.html#datareconciliation.network.FlowNetwork) as a flowsheet.

Parameters:

**net**`FlowNetwork`

Network with a `layout` (unit coordinates) and optional `routes`.

**values**`mapping`, `optional`

Value to print under the name of every stream.

**measured**[iterable](https://docs.python.org/3/glossary.html#term-iterable)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Measured streams; each gets an `FI` instrument bubble.

**classes**`mapping`, `optional`

`stream->class` (`redundant`, `nonredundant`, `observable`, `unobservable`); the stream is drawn in the colour of its class.

**highlight**[iterable](https://docs.python.org/3/glossary.html#term-iterable)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Streams drawn thick in vermilion (for example a stream with a gross error).

Returns:

[`matplotlib.axes.Axes`](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes)

## Examples using `datareconciliation.plotting.plot_network`

!

[From flowsheet to equations: the incidence matrix](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_01_incidence.html)

From flowsheet to equations: the incidence matrix

!

[Observability and redundancy, meter by meter](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_02_meter_by_meter.html)

Observability and redundancy, meter by meter

!

[Classifying a larger network: the steam system](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_03_steam_network.html)

Classifying a larger network: the steam system

!

[Observability and redundancy: the heat exchanger with a bypass](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_04_bypass.html)

Observability and redundancy: the heat exchanger with a bypass

!

[Reconciling a plant with unmeasured flows](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_02_partially_measured.html)

Reconciling a plant with unmeasured flows

!

[Minimum observable networks of the ammonia plant](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_04_ammonia.html)

Minimum observable networks of the ammonia plant
