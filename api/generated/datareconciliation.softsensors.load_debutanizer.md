> Debutanizer column: inputs u1 … u7 and the C4 content y. Inputs (Fortuna et al. 2007): u1 top temperature, u2 top pressure, u3 reflux flow, u4 flow to the next process, u5 temperature of the sixth tray, u6 and u7 bottom…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_debutanizer.html

# datareconciliation.softsensors.load_debutanizer

datareconciliation.softsensors.load_debutanizer()[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/datasets.html#load_debutanizer)

Debutanizer column: inputs `u1` … `u7` and the C4 content `y`.

Inputs (Fortuna et al. 2007): u1 top temperature, u2 top pressure, u3 reflux flow, u4 flow to the next process, u5 temperature of the sixth tray, u6 and u7 bottom temperatures. The target is the butane content of the bottom flow, measured by a gas chromatograph on the overhead of the deisopentanizer; its providers shifted it by eight samples to compensate the analyser delay. Sampling: 15 min (normalised data).

## Examples using `datareconciliation.softsensors.load_debutanizer`

!

[The debutanizer column: a soft-sensor problem and its delays](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_01_debutanizer.html)

The debutanizer column: a soft-sensor problem and its delays

!

[Validation that respects time](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_02_validation.html)

Validation that respects time

!

[From a static regression to a dynamic soft sensor](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_03_models.html)

From a static regression to a dynamic soft sensor
