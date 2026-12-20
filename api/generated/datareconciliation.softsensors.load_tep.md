> Tennessee Eastman data of Braatz et al. for one fault (0 = normal). part="train" gives 480 samples (500 for the normal data); the fault was introduced one hour into the simulation and all recorded samples follow it;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_tep.html

# datareconciliation.softsensors.load_tep

datareconciliation.softsensors.load_tep(*fault=0*, *part='train'*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/datasets.html#load_tep)

Tennessee Eastman data of Braatz et al. for one fault (0 = normal).

`part="train"` gives 480 samples (500 for the normal data); the fault was introduced one hour into the simulation and all recorded samples follow it; `part="test"` gives 960 samples with the fault introduced after sample 160 (8 h). Sampling: 3 min. Columns: 41 measurements `XMEAS(i)` and 11 manipulated variables `XMV(i)`.

## Examples using `datareconciliation.softsensors.load_tep`

!

[Fault detection on the Tennessee Eastman process](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_01_tep.html)

Fault detection on the Tennessee Eastman process

!

[From an alarm to a cause: contributions](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_02_diagnosis.html)

From an alarm to a cause: contributions
