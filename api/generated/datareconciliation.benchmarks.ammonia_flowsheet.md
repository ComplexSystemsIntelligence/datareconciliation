> Simplified ammonia process (Narasimhan and Jordache, 1999, Fig. 10-1). Five units, eight streams, overall mass flows only. Fresh feed F1 and the recycle F7 are mixed in unit N1;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.ammonia_flowsheet.html

# datareconciliation.benchmarks.ammonia_flowsheet

datareconciliation.benchmarks.ammonia_flowsheet()[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/benchmarks/classics.html#ammonia_flowsheet)

Simplified ammonia process (Narasimhan and Jordache, 1999, Fig. 10-1).

Five units, eight streams, overall mass flows only. Fresh feed F1 and the recycle F7 are mixed in unit N1; F2, F3 and F4 pass units N2 (the reactor) and N3 in series; unit N4 separates F4 into the product F6 and F5, which unit N5 splits into the recycle F7 and the purge F8. The structure was reconstructed from the constraint matrix, the fundamental cutsets and the spanning trees given in Examples 10-5 to 10-8 of the book.

Returns:

**net**`FlowNetwork`

**cost**`Series`

Sensor costs of Table 10-4.

## Examples using `datareconciliation.benchmarks.ammonia_flowsheet`

!

[Minimum observable networks of the ammonia plant](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_04_ammonia.html)

Minimum observable networks of the ammonia plant

!

[Adding redundancy: precision, estimability and fault detection](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_05_redundancy.html)

Adding redundancy: precision, estimability and fault detection
