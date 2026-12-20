> Serial compensation of Narasimhan and Mah, with the global test as detector. While the global test of the (compensated) residuals fails, the bias with the largest GLR statistic is identified, its magnitude b* is estimated, and…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.serial_compensation.html

# datareconciliation.gross.serial_compensation

datareconciliation.gross.serial_compensation(*A*, *y*, *sigma*, *measured=None*, *names=None*, *alpha=0.05*, *max_steps=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/gross.html#serial_compensation)

Serial compensation of Narasimhan and Mah, with the global test as detector.

While the global test of the (compensated) residuals fails, the bias with the largest GLR statistic is identified, its magnitude `b*` is estimated, and the measurement is *compensated*, `y_j<-y_j-b*`, instead of being deleted. The measurement keeps its place in the network, so no observability is lost; the price is that a wrong early estimate is carried into the later stages (Narasimhan and Jordache, 1999, Algorithm 8-2).

Returns a [`GrossErrorReport`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.GrossErrorReport.html#datareconciliation.gross.GrossErrorReport) whose `history` lists, stage by stage, the global statistic, its critical value, the identified measurement and the estimated magnitude; `result` is the reconciliation of the compensated measurements.
