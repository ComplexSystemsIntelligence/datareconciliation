> Benchmark processes with known truth: the running examples of the book. The teaching plant, the steam network, the heat exchanger, the CSTR and the polymerisation reactor.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/benchmarks.html

# Benchmarks

Benchmark processes with known truth: the running examples of the book.

The teaching plant, the steam network, the heat exchanger, the CSTR and the polymerisation reactor.

## Classes

| [`CSTR`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.CSTR.html#datareconciliation.benchmarks.CSTR)([q, V, rho, Cp, dH, E_R, k0, UA]) |  |
|---|---|
| [`PolymerReactor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.PolymerReactor.html#datareconciliation.benchmarks.PolymerReactor)([a0, a1, a2, T0, W, grades]) |  |

## Functions

| [`simulate_cstr`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_cstr.html#datareconciliation.benchmarks.simulate_cstr)([t_end, dt, Tc, CAf, Tf, ...]) | Simulate the CSTR with piecewise-constant inputs sampled every `dt`. |
|---|---|
| [`teaching_plant`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)() | The running example of the book: a reactor--separator loop with recycle and purge. |
| [`recycle_plant`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.recycle_plant.html#datareconciliation.benchmarks.recycle_plant)() | Alias of [`teaching_plant()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant) kept for backward compatibility. |
| [`steam_network`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.steam_network.html#datareconciliation.benchmarks.steam_network)() | A steam and condensate network: 9 units and 16 streams. |
| [`utility_network`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.utility_network.html#datareconciliation.benchmarks.utility_network)() | Alias of [`steam_network()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.steam_network.html#datareconciliation.benchmarks.steam_network) kept for backward compatibility. |
| [`consistent_flows`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.consistent_flows.html#datareconciliation.benchmarks.consistent_flows)(net, guess) | Project an arbitrary flow vector onto the balance subspace (least change). |
| [`make_measurements`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.make_measurements.html#datareconciliation.benchmarks.make_measurements)(x_true, sigma[, n, bias, ...]) | Noisy measurements of the true values, with optional constant biases. |
| [`simulate_blending`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_blending.html#datareconciliation.benchmarks.simulate_blending)([n, dt, area, k_out, seed, sd]) | Tank with feeds F1 (concentration c1) and F2 (c2) and gravity outflow. |
| [`simulate_positioning`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_positioning.html#datareconciliation.benchmarks.simulate_positioning)([n, distance, sd, ...]) | Two tags on a forklift moving along a track, measured with noise. |
| [`simulate_polymer`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_polymer.html#datareconciliation.benchmarks.simulate_polymer)([days, dt, grade_days, ...]) | Simulate the reactor; time in hours, flows in t/h. |
| [`heat_exchanger_bypass`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.heat_exchanger_bypass.html#datareconciliation.benchmarks.heat_exchanger_bypass)() | Heat exchanger with a bypass (Narasimhan and Jordache, 1999, Fig. |
| [`ammonia_flowsheet`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.ammonia_flowsheet.html#datareconciliation.benchmarks.ammonia_flowsheet)() | Simplified ammonia process (Narasimhan and Jordache, 1999, Fig. |
| [`ripps_example`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.ripps_example.html#datareconciliation.benchmarks.ripps_example)() | Single unit with four streams of known composition (Ripps, 1965). |
| [`crowe_leak_example`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.crowe_leak_example.html#datareconciliation.benchmarks.crowe_leak_example)() | Three units in series with a leak in the second one (Crowe et al., 1983). |
