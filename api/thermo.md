> Thermodynamic relations used as reconciliation constraints. Only what the examples of the book need: the Antoine equation for vapour pressures and Raoult’s law for ideal vapour–liquid equilibrium, and a polynomial enthalpy for…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/thermo.html

# Thermodynamic relations

Thermodynamic relations used as reconciliation constraints.

Only what the examples of the book need: the Antoine equation for vapour pressures and Raoult’s law for ideal vapour–liquid equilibrium, and a polynomial enthalpy for sensible heat. The constants are the classical Antoine constants in mmHg and degrees Celsius.

Antoine vapour pressures, Raoult equilibrium and polynomial enthalpies as constraints.

## Functions

| [`antoine`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.antoine.html#datareconciliation.thermo.antoine)(T, component) | Vapour pressure in mmHg at temperature `T`in degrees Celsius. |
|---|---|
| [`raoult_k`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.raoult_k.html#datareconciliation.thermo.raoult_k)(T, P, component) | Equilibrium ratio K = y/x of an ideal mixture (Raoult's law). |
| [`bubble_composition`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.bubble_composition.html#datareconciliation.thermo.bubble_composition)(T, P[, light, heavy]) | Liquid and vapour mole fractions of the light component of an ideal binary at T, P. |
| [`enthalpy_poly`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.enthalpy_poly.html#datareconciliation.thermo.enthalpy_poly)(T, cp0[, cp1, Tref]) | Sensible enthalpy (kJ/kg) for cp = cp0 + cp1 T (kJ/kg/K), relative to Tref (degC). |

## Constants

| [`ANTOINE`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.ANTOINE.html#datareconciliation.thermo.ANTOINE) | Antoine constants (log10 P[mmHg] = A - B / (C + T[degC])) |
|---|---|
