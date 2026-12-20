> Process networks: units (nodes), streams (edges) and their balance equations. A FlowNetwork describes a flowsheet as a directed graph. Every stream leaves one node and enters another;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/network.html

# Process networks

Process networks: units (nodes), streams (edges) and their balance equations.

A [`FlowNetwork`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.network.FlowNetwork.html#datareconciliation.network.FlowNetwork) describes a flowsheet as a directed graph. Every stream leaves one node and enters another; the special node `"ENV"` stands for the plant boundary (feeds come from it, products go to it). The total mass balance of each internal unit is one linear equation, so the whole network is summarised by its incidence matrix `A` (units x streams) and the constraint `Ax=0`.

FlowNetwork: units, streams, the incidence matrix and the flowsheet layout.

## Classes

| [`FlowNetwork`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.network.FlowNetwork.html#datareconciliation.network.FlowNetwork)(streams[, units, layout, routes]) | A flowsheet given by its streams. |
|---|---|

## Constants

| [`ENV`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.network.ENV.html#datareconciliation.network.ENV) | str(object='') -> str str(bytes_or_buffer[, encoding[, errors]]) -> str |
|---|---|
