> Balances are not only about mass and energy. On an assembly line the time a product spends at a workstation is the sum of the times of its activities, and the lead time of the line is the sum of the station and transfer times.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_07_activity_time.html

# Sensors for activity-time monitoring on an assembly line

Balances are not only about mass and energy. On an assembly line the time a product spends at a workstation is the sum of the times of its activities, and the lead time of the line is the sum of the station and transfer times. Ruppert and Abonyi (2018) used such time balances to reconcile the activity times measured by different sources and to detect faulty activities. The question of this example is which times to measure.

The line has four stations with two activities each (16 times in all). The candidate sources differ in cost and precision: activity times from instrumented tools or cameras (standard deviation 1.5 s, cost 3), station cycle times from PLC time stamps (0.5 s, cost 1), transfer times from RFID gates (1 s, cost 1.5) and the lead time from the MES (2 s, cost 0.5). The nominal times and the sensor data are assumptions of the example, not measurements of a real line. The design must estimate every activity time and should reveal a faulty time source: the objectives are cost, the sum of the variances of the eight activity times, and the smallest power of the measurement test, over the installed sensors, for an error of 8 s in one source (a missed scan or a clock offset).

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
from datareconciliation.placement import ([SensorPlacementProblem](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.SensorPlacementProblem.html#datareconciliation.placement.SensorPlacementProblem),
                                          [nondominated](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.nondominated.html#datareconciliation.placement.nondominated), [nsga2](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.nsga2.html#datareconciliation.placement.nsga2))

act = [f"a{k}{i}" for k in range(1, 5) for i in (1, 2)]    # activities
names = act + ["c1", "c2", "c3", "c4", "t12", "t23", "t34", "L"]
n = len(names)
A = [np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)((5, n))
for k in range(4):                     # station time = sum of activities
    A[k, names.index(f"c{k + 1}")] = 1
    A[k, [names.index(f"a{k + 1}1"), names.index(f"a{k + 1}2")]] = -1
A[4, names.index("L")] = 1             # lead time = stations + transfers
for v in ["c1", "c2", "c3", "c4", "t12", "t23", "t34"]:
    A[4, names.index(v)] = -1
sigma = [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[[np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(8, 1.5), [np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(4, 0.5), [np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(3, 1.0), 2.0]
cost = [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[[np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(8, 3.0), [np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(4, 1.0), [np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(3, 1.5), 0.5]
problem = [SensorPlacementProblem](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.SensorPlacementProblem.html#datareconciliation.placement.SensorPlacementProblem)(A=A, sigma=sigma, cost=cost,
                                 key=list(range(8)),
                                 objectives=("cost", "trace", "-min_power"),
                                 bias=8.0, absolute=True)
res = [nsga2](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.nsga2.html#datareconciliation.placement.nsga2)(problem, pop_size=60, generations=80, seed=0)
front = res.to_frame(problem)
front["min_power"] = -front.pop("-min_power")
front["sensors"] = [" ".join(names[i] for i in s) for s in front["sensors"]]
print(f"designs on the front: {len(front)}, "
      f"evaluated: {res.n_evaluations} of {2 ** n}")
cheap = front[front["min_power"] >= 0.5].sort_values("cost").iloc[0]
print(f"cheapest design with power >= 0.5: cost {cheap['cost']:.1f}, "
      f"trace {cheap['trace']:.2f} s^2, power {cheap['min_power']:.2f}")
print("  sensors:", cheap["sensors"])
# check against complete enumeration (65,536 sets)
full = problem.enumerate()
full = full[full["observable"]]
G = [np.c_](https://numpy.org/doc/stable/reference/generated/numpy.c_.html#numpy.c_)[full["cost"], full["trace"], -full["min_power"]]
exact = G[[nondominated](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.nondominated.html#datareconciliation.placement.nondominated)(G)]
found = {tuple([np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(r, 6)) for r in res.F}
hit = sum(tuple([np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(r, 6)) in found for r in exact)
print(f"exact front: {len(exact)} designs, found by NSGA-II: {hit}")

```

```
designs on the front: 10, evaluated: 1809 of 65536
cheapest design with power >= 0.5: cost 28.0, trace 9.47 s^2, power 0.79
  sensors: a11 a12 a21 a22 a31 a32 a41 a42 c1 c2 c3 c4
exact front: 10 designs, found by NSGA-II: 10

```

The front projected on cost and precision, coloured by detection power.

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.9))
sc = ax.scatter(front["cost"], front["trace"], c=front["min_power"],
                cmap="viridis", vmin=0, vmax=1, s=22)
ax.scatter([cheap["cost"]], [cheap["trace"]], s=90, facecolor="none",
           edgecolor=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"], lw=1.6,
           label="cheapest with power $\\geq$ 0.5")
fig.colorbar(sc, ax=ax, label="smallest power (8 s error)")
ax.set_xlabel("cost")
ax.set_ylabel("sum of variances of activities (s$^2$)")
ax.legend(fontsize=7, loc="upper right")
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 07 activity time](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_07_activity_time_001.png)

**Total running time of the script:** (0 minutes 17.283 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
