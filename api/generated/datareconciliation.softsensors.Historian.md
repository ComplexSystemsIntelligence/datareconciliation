> Time-stamped values of named tags, kept in memory. read returns a wide frame (time x tags) with the values recorded in a time window; write adds values.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.Historian.html

# datareconciliation.softsensors.Historian

classdatareconciliation.softsensors.Historian[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/deploy.html#Historian)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Time-stamped values of named tags, kept in memory.

`read` returns a wide frame (time x tags) with the values recorded in a time window; `write` adds values. Recorded data are loaded with `from_frame()` and released sample by sample with `until` to replay them as if they were arriving online.

advance(*time*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/deploy.html#Historian.advance)

Move the replay clock: only values up to `time` are visible.
