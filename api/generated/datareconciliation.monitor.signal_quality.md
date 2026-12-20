> Basic validity checks of one raw signal before it reaches reconciliation. Flags per sample: missing; out_of_range outside [low, high];

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.signal_quality.html

# datareconciliation.monitor.signal_quality

datareconciliation.monitor.signal_quality(*x*, *low=None*, *high=None*, *frozen_window=12*, *spike_z=6.0*, *max_gap=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/monitor.html#signal_quality)

Basic validity checks of one raw signal before it reaches reconciliation.

Flags per sample: `missing`; `out_of_range` outside `[low,high]`; `frozen` when the value has not changed over `frozen_window` samples (a typical symptom of a failed transmitter or a stuck interface); `spike` when the jump from the previous sample exceeds `spike_z` robust standard deviations (median absolute deviation of the differences); `stale` when more than `max_gap` samples passed since the last valid value.
