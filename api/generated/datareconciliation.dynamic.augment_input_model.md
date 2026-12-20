> Augment a state-space model with random-walk input states. Returns the matrices (F_a, H_a, Q_a, R_a) of the model in which the unknown inputs u became states: [x; u]+ = [[F, B], [0, I]] [x; u].

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.augment_input_model.html

# datareconciliation.dynamic.augment_input_model

datareconciliation.dynamic.augment_input_model(*F*, *B*, *H*, *Q_state*, *R*, *input_variance*, *input_measured=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/dynamic.html#augment_input_model)

Augment a state-space model with random-walk input states.

Returns the matrices `(F_a,H_a,Q_a,R_a)` of the model in which the unknown inputs `u` became states: `[x;u]+=[[F,B],[0,I]][x;u]`. If some inputs are also measured, pass `input_measured` (boolean mask); the corresponding rows are appended to `H_a` (their noise variances must then be included in `R`).
