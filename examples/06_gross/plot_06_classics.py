"""
The tests on classical data: a biased meter and an unsuspected leak
===================================================================

Two classical examples, reconciled with their published data. In the heat
exchanger with a bypass of Narasimhan and Jordache (1999, Examples 7-1 to
7-4) the meter of stream 2 reads 4 units too high; the example computes the
global test, the constraint (nodal) tests, the measurement test and the GLR
test of the book. In the example of Crowe, Garcia Campos and Hrymak (1983,
Example 2) three units in series lose 5 units through a leak in the second
one, which is not in the model; the imbalances of all envelopes of units and
the GLR test with leak hypotheses point at it.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:bias]
from datareconciliation import (glr_test, global_test, measurement_test,
                                nodal_test, reconcile_linear)
from datareconciliation.benchmarks import heat_exchanger_bypass

net, data = heat_exchanger_bypass()
A, names = net.incidence(), net.stream_names
y = data["measured"].to_numpy().copy()
y[1] = 68.45                                 # stream 2 biased by +4
res = reconcile_linear(A, y, np.ones(6), names=names)
print("reconciled:", np.round(res.x_hat, 2))
print(f"global test: {global_test(res)['statistic']:.3f}")
print("nodal tests:", nodal_test(res)["z"].abs().round(4).to_list())
mt = measurement_test(res)
print("measurement tests:", mt["z"].abs().round(4).to_list())
print("GLR:", glr_test(res).set_index("location")["statistic"]
      .reindex(names).round(4).to_list())
# [/snippet:bias]

# [snippet:leak]
from datareconciliation.benchmarks import crowe_leak_example

net2, d2 = crowe_leak_example()
A2 = net2.incidence()
y2, s2 = d2["measured"].to_numpy(), d2["sigma"].to_numpy()
units = ["U1", "U2", "U3"]
for env in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]:
    row = A2[list(env)].sum(axis=0)          # balance of the envelope
    e = row @ y2
    print(f"envelope {'+'.join(units[k] for k in env):9s} imbalance "
          f"{e:5.1f}  |z| = {abs(e) / np.sqrt(row @ (s2**2 * row)):.2f}")
r2 = reconcile_linear(A2, y2, s2, names=net2.stream_names)
print(f"global test {global_test(r2)['statistic']:.2f}, "
      f"reconciled {np.round(r2.x_hat, 3)}")
print(glr_test(r2, A=A2, leaks=True)[["type", "location", "statistic",
                                      "magnitude"]].round(3).to_string())
A3 = np.column_stack([A2, [0, -1, 0]])       # the leak as a stream
m3 = np.r_[np.ones(4, bool), False]
r3 = reconcile_linear(A3, np.r_[y2, np.nan], np.r_[s2, np.nan], measured=m3)
print(f"with the leak: {np.round(r3.x_hat, 2)}, "
      f"global test {global_test(r3)['statistic']:.3f}")
# [/snippet:leak]

# %%
# Test statistics of the biased heat exchanger example, squared where
# needed so that all are on the chi-square(1) scale of the GLR test.
fig, ax = plt.subplots(figsize=(6.0, 2.5))
pos = np.arange(6)
glr = glr_test(res).set_index("location")["statistic"].reindex(names)
ax.bar(pos - 0.2, mt["z"].abs() ** 2, 0.4, color=PALETTE["gray"],
       label="measurement test, squared")
ax.bar(pos + 0.2, glr, 0.4, color=PALETTE["blue"], label="GLR test")
ax.axhline(1.96 ** 2, color=PALETTE["orange"], ls="--", lw=1,
           label="5 % critical value (3.84)")
ax.set_xticks(pos, names)
ax.set_ylabel("test statistic")
ax.legend(fontsize=7, loc="upper right")
plt.show()
