> Gross error detection and identification. All tests work on the projected balance residual r = G y + c of a linear (or linearised) reconciliation problem, whose covariance is V = G Sigma G^T.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/gross.html

# Gross-error detection

Gross error detection and identification.

All tests work on the projected balance residual `r=Gy+c` of a linear (or linearised) reconciliation problem, whose covariance is `V=GSigmaG^T`.

- global test – one chi-square statistic for the whole network;

- nodal test – one standardised statistic per (projected) constraint;

- measurement test – one standardised statistic per adjusted measurement;

- GLR test – likelihood ratio for a bias in a sensor or a leak in a unit;

- serial elimination – the classical strategy that removes the most suspect measurement, reconciles again and repeats until the global test is passed.

Global, nodal, measurement and GLR tests, serial elimination and power simulation.

## Classes

| [`GrossErrorReport`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.GrossErrorReport.html#datareconciliation.gross.GrossErrorReport)(suspects, result, history) |  |
|---|---|

## Functions

| [`sidak`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.sidak.html#datareconciliation.gross.sidak)(alpha, m) | Sidak-corrected level for `m`simultaneous tests (overall level `alpha`). |
|---|---|
| [`global_test`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.global_test.html#datareconciliation.gross.global_test)(res[, alpha]) |  |
| [`nodal_test`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.nodal_test.html#datareconciliation.gross.nodal_test)(res[, alpha]) | Standardised projected constraint residuals `r_i/sqrt(V_ii)`. |
| [`measurement_test`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.measurement_test.html#datareconciliation.gross.measurement_test)(res[, alpha]) | Measurement test of Mah and Tamhane: standardised adjustments. |
| [`glr_test`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.glr_test.html#datareconciliation.gross.glr_test)(res[, A, leaks, alpha]) | Generalised likelihood ratio test for biases (and optionally leaks). |
| [`serial_elimination`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.serial_elimination.html#datareconciliation.gross.serial_elimination)(A, y, sigma[, measured, ...]) | Serial elimination with the global test as stopping rule. |
| [`serial_compensation`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.serial_compensation.html#datareconciliation.gross.serial_compensation)(A, y, sigma[, measured, ...]) | Serial compensation of Narasimhan and Mah, with the global test as detector. |
| [`power_simulation`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.power_simulation.html#datareconciliation.gross.power_simulation)(A, x_true, sigma, measured, ...) | Monte Carlo estimate of the detection power and of the correct identification rate of the measurement test for one bias. |
