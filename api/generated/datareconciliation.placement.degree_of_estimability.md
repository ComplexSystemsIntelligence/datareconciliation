> Smallest number of measured variables whose loss makes variable j unobservable. 0: j is not observable now; 1: observable, but one sensor failure can make it unobservable;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.degree_of_estimability.html

# datareconciliation.placement.degree_of_estimability

datareconciliation.placement.degree_of_estimability(*A*, *q*, *j*, *max_order=3*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/placement.html#degree_of_estimability)

Smallest number of measured variables whose loss makes variable `j` unobservable.

0: `j` is not observable now; 1: observable, but one sensor failure can make it unobservable; and so on (the *degree of estimability* of Bagajewicz and Sánchez, 1999). Searched exhaustively up to `max_order`; `max_order+1` means “at least that many”.

## Examples using `datareconciliation.placement.degree_of_estimability`

!

[Adding redundancy: precision, estimability and fault detection](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_05_redundancy.html)

Adding redundancy: precision, estimability and fault detection
