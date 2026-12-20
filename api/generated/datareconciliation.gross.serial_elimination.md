> Serial elimination with the global test as stopping rule. While the global test fails, the measurement with the largest measurement test statistic is declared suspect, treated as unmeasured, and the problem is reconciled again.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.serial_elimination.html

# datareconciliation.gross.serial_elimination

datareconciliation.gross.serial_elimination(*A*, *y*, *sigma*, *measured=None*, *names=None*, *alpha=0.05*, *max_removals=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/gross.html#serial_elimination)

Serial elimination with the global test as stopping rule.

While the global test fails, the measurement with the largest measurement test statistic is declared suspect, treated as unmeasured, and the problem is reconciled again. Measurements whose removal would make the network unobservable are never removed.
