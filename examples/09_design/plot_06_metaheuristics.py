"""
Multi-objective metaheuristics on the steam network
===================================================

The steam network has sixteen streams and therefore 65,536 sensor sets. That
is still small enough to enumerate every set and find the exact Pareto front
of cost against the sum of the estimation variances, so the three
metaheuristics of the chapter -- NSGA-II, MOGA and multi-objective simulated
annealing -- can be judged against the truth. The quality of a front is its
hypervolume: the area of the objective plane that it dominates up to a
reference point, as a fraction of the hypervolume of the exact front.

The meter precisions (2.5 percent of the flow, at least 0.5 t/h) and the
costs (growing with the square root of the flow, a stand-in for the pipe
diameter) are assumptions of this example.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.benchmarks import steam_network
from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:metaheuristics]
from datareconciliation.placement import (SensorPlacementProblem,
                                          hypervolume_2d, moga, mosa,
                                          nondominated, nsga2)

net, x = steam_network()
A = net.incidence()
sigma = (0.025 * x).clip(lower=0.5).to_numpy()
cost = np.round(1 + np.sqrt(x.to_numpy()) / 4, 1)
objectives = ("cost", "trace")

exact = SensorPlacementProblem(A=A, sigma=sigma, cost=cost,
                               objectives=objectives).enumerate()
exact = exact[exact["observable"]]
F = exact[["cost", "trace"]].to_numpy()
front = F[nondominated(F)]
ref = (cost.sum() + 1.0, 1.05 * F[:, 1].max())
hv_exact = hypervolume_2d(front, ref)
print(f"observable sets: {len(exact)}, exact front: {len(front)} designs")

runs = {}
for name, algo, kw in [("NSGA-II", nsga2, dict(pop_size=40, generations=50)),
                       ("MOGA", moga, dict(pop_size=40, generations=50)),
                       ("MOSA", mosa, dict(iterations=2000))]:
    share = []
    for seed in range(5):
        prob = SensorPlacementProblem(A=A, sigma=sigma, cost=cost,
                                      objectives=objectives)
        res = algo(prob, seed=seed, ref=ref, **kw)
        share.append(hypervolume_2d(res.F, ref) / hv_exact)
        runs.setdefault(name, res)
    print(f"{name:8s} evaluations {res.n_evaluations:5d}, hypervolume "
          f"{np.mean(share):.4f} (min {np.min(share):.4f} of 5 runs)")
# [/snippet:metaheuristics]

# %%
# Left: the exact front and the fronts found by one run of each method.
# Right: share of the exact hypervolume against the number of evaluated
# designs.
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))
ax = axes[0]
ax.scatter(F[:, 0], F[:, 1], s=2, color=PALETTE["gray"], alpha=0.08,
           rasterized=True, label="all observable sets")
fr = front[np.argsort(front[:, 0])]
ax.step(fr[:, 0], fr[:, 1], where="post", color="black", lw=1.0,
        label="exact front")
colors = {"NSGA-II": PALETTE["blue"], "MOGA": PALETTE["orange"],
          "MOSA": PALETTE["green"]}
marks = {"NSGA-II": "o", "MOGA": "s", "MOSA": "^"}
for name, res in runs.items():
    ax.scatter(res.F[:, 0], res.F[:, 1], s=14, marker=marks[name],
               facecolor="none", edgecolor=colors[name], label=name)
ax.set_ylim(0, 60)
ax.set_xlabel("cost")
ax.set_ylabel("sum of variances (t/h)$^2$")
ax.legend(fontsize=7, loc="upper right", frameon=True, framealpha=0.95)
ax = axes[1]
for name, res in runs.items():
    h = res.history
    ax.plot(h["evaluations"], h["hypervolume"] / hv_exact, color=colors[name],
            label=name)
ax.set_xlabel("evaluated designs")
ax.set_ylabel("share of exact hypervolume")
ax.set_ylim(0.7, 1.005)
ax.legend(fontsize=7, loc="lower right")
fig.tight_layout()
plt.show()
