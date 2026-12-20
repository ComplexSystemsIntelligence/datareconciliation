"""
Model errors: a leak that the model does not know about
=======================================================

Reconciliation trusts the model. If the separator of the teaching plant loses
6 kg/h through a relief valve that is not in the model, the separator balance is
wrong, and least squares makes the meters pay for it. The example measures all
seven flows and compares four treatments:

1. the exact model: the leak is smeared over the meters and the global test
   rejects;
2. the GLR test with leak hypotheses: it compares "a bias in meter j" with "a
   leak in unit i" and ranks the separator leak first;
3. the leak added to the model as an unmeasured stream from the separator to
   the environment: the balances close and the leak is estimated;
4. a model uncertainty: the separator balance is given its own standard
   deviation, so that the balance error competes with the measurement errors.
"""

# %%
import numpy as np
import pandas as pd

from datareconciliation import global_test, glr_test, reconcile_linear
from datareconciliation.benchmarks import make_measurements, teaching_plant

# [snippet:leak]
net, x_true = teaching_plant()
B = net.incidence()
sigma = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])
x_leak = x_true.copy()
x_leak["F4"] -= (
    6.0  # 6 kg/h leave the separator through a leak, not as product
)
x_leak["F1"] += 0.0  # fresh feed unchanged; product is 6 kg/h lower
rng = np.random.default_rng(2)
Y = x_leak.to_numpy() + rng.normal(0, sigma, (200, 7))
exact = [reconcile_linear(B, y, sigma, names=net.stream_names) for y in Y]
print(
    "global test rejects in %d of 200 samples"
    % sum(global_test(r)["gross_error"] for r in exact)
)
print(
    "mean adjustment / sigma:",
    pd.Series(
        np.mean([r.adjustment for r in exact], 0) / sigma,
        index=net.stream_names,
    )
    .round(2)
    .to_dict(),
)
# [/snippet:leak]

# [snippet:glr]
g = glr_test(exact[0], A=B, leaks=True)
print(g.head(4).to_string(index=False))
# [/snippet:glr]

# [snippet:fix]
B_leak = np.column_stack(
    [B, [0, 0, -1, 0]]
)  # unmeasured leak stream from S1 to the environment
r_leak = [
    reconcile_linear(
        B_leak,
        np.r_[y, np.nan],
        np.r_[sigma, 1.0],
        np.r_[np.ones(7, bool), False],
    )
    for y in Y
]
print(
    "leak estimate: %.2f +- %.2f kg/h"
    % (np.mean([r.x_hat[-1] for r in r_leak]), r_leak[0].std_hat[-1])
)
r_soft = [
    reconcile_linear(B, y, sigma, model_cov=[0.0, 0.0, 4.0, 0.0])
    for y in Y
]
print(
    "global test with model uncertainty rejects in %d of 200 samples"
    % sum(global_test(r)["gross_error"] for r in r_soft)
)
# [/snippet:fix]
