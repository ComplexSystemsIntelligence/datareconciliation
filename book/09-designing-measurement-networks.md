# 9 Designing measurement networks

> Everything reconciliation can do is decided when the meters are placed: which variables are observable, which measurements are redundant, which gross errors can be detected and told apart, and how precise the results can be.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html

## Chapter 9
Designing measurement networks

Everything reconciliation can do is decided when the meters are placed: which variables are observable, which measurements are redundant, which gross errors can be detected and told apart, and how precise the results can be. All of these properties follow from the model and the precision of the candidate sensors, so the network can be designed by computation before a single meter is bought. The chapter first states what makes a network good and turns the criteria into numbers — the structure of the balances through a QR decomposition, the precision through the eigenvalues of an information matrix, the detection of faults through the power of the measurement test. It then reproduces the classical designs of an ammonia plant, searches the Pareto front of cost and precision exhaustively, greedily and with multi-objective metaheuristics, extends the design to several operating regimes with local linear models, and closes with two applications: a heat exchanger network and the monitoring of activity times on an assembly line.

| Question | Which variables should be measured, and with which instruments? |
|---|---|
| Given | The model (or local linear models of several regimes); candidate sensors with their uncertainty and cost; the key variables |
| Assumptions | The model and the sensor uncertainties are known; costs are additive |
| Result | Pareto-optimal sensor sets with their precision, redundancy, estimability and fault-detection power |
| In the package | placement.SensorPlacementProblem, placement_criteria, nsga2, moga, mosa, greedy_placement, backward_elimination |
|  |

### 9.1 What makes a good measurement network

A measurement network is good when it serves the purpose of the data, and the purposes are many: accounting needs a precise product flow, an environmental report a defensible loss, an optimiser consistent yields, and a maintenance team a warning when an instrument fails. Five properties cover most purposes, and each has appeared in an earlier chapter.

Observability

Every key variable must be estimable (section [3.4](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-280003.4)).

Precision

The key variables must be estimated precisely enough; their covariance follows from ([4.4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-38003r4)) and ([4.6](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-40003r6)) with the model and Σ alone, before any measurement is taken.

Redundancy

Only redundant measurements are corrected and tested; a nonredundant meter can fail without anyone noticing (section [6.3](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-660006.3)).

Detectability

A gross error of a given size should be detected with a given probability and located; equivalent sets defeat location (section [3.6](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-300003.6)).

Reliability

Key variables should remain observable when a meter fails — redundancy seen from the other side [[59](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@bagajewicz1997)].

Cost is the counterweight of all five. The classical formulation of Bagajewicz minimises the cost of the meters subject to precision constraints on the key variables [[6](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@bagajewicz2010), [59](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@bagajewicz1997)]; Madron and Veverka chose the measured points of balancing systems by linear models and costs [[5](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@veverka1997), [60](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@madron1992)]. With a binary decision qj∈{0,1} for every candidate sensor,

| min⁡q∈{0,1}n∑jcjqjsubject toσ^k(q)≤σkmax,k∈K, | (9.1) |
|---|---|

where K is the set of key variables. The problem is a nonlinear integer program — σ^k depends on q through a projection and a matrix inverse — and it is NP-hard in general. Bounds such as σkmax are, moreover, often not known in advance: the engineer wants to see what a better network would buy before deciding what to buy. This is why the rest of the chapter treats the objectives side by side and searches for the Pareto front, the sensor sets that no other set beats in every objective at once, as Dörgő and Abonyi proposed for reconciliation-based placement [[61](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@dorgo2019)]. To do so, each property must become a number that can be computed quickly for any candidate set.

Structure from a QR decomposition. Every flow vector that satisfies Ax=0 can be written as x=Nz, where the columns of N form an orthonormal basis of the null space of A and z collects n−rank ⁡A independent coordinates — as many as the network has degrees of freedom. A pivoted QR decomposition of AT delivers both rank ⁡A and N in one stable step: the first rank ⁡A columns of Q span the row space of A, the remaining ones its null space. The measurements of a sensor set q see the coordinates through the rows Nq of N that belong to the measured variables. Three structural properties follow. The set makes variable jobservable when row j of N is a combination of the rows of Nq. Its degree of redundancy is the number of independent checks that the measurements must pass, |q|−rank ⁡Nq: the dimension of the left null space of Nq, which is the rank of the projected constraint matrix G of chapter [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004) and the number of degrees of freedom of the global test. The degree of estimability of variable j is the smallest number of sensors whose failure makes j unobservable [[62](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@bagajewicz1999)]: 0 for an unobservable variable, 1 when a single failure is enough, and so on.

Precision from the information matrix. With measurements yq=Nqz+𝜀 and cov ⁡𝜀=Σq, the Fisher information of the coordinates is

| F(q)=NqTΣq−1Nq,cov⁡x^=NF−1NT. | (9.2) |
|---|---|

The information matrix integrates the two ingredients of every design, the uncertainty of the sensors and the structure of the balances, and it is singular exactly when some direction of the flows is not determined. Its eigenvalues measure how well the flows are known, and the classical criteria of optimal experimental design apply. A-optimality minimises tr ⁡(NF−1NT), the sum of the variances of the estimates — the measure J that Narasimhan and Jordache use for sensor network design [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999)]; restricted to the key variables it becomes the sum of their variances. D-optimality maximises log ⁡det ⁡F, the volume of information, and E-optimality maximises the smallest eigenvalue λmin(F), the information in the worst-determined direction. With an orthonormal N the eigenvalues do not depend on the choice of the basis, so the three criteria are properties of the sensor set.

Fault detection from the power of the measurement test. A design is meant to reveal failing instruments as well as to estimate. For a bias b in sensor j the standardised adjustment of the measurement test (chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006)) has the mean

| δj=bWjjσj2,πj=Φ(−zc+δj)+Φ(−zc−δj), | (9.3) |
|---|---|

where Wjj is the variance of the adjustment and zc the Šidák-corrected critical value; πj is the probability that the test flags the bias. A nonredundant sensor has Wjj=0 and power zero. The smallest power over the installed sensors is a demanding but honest objective: a network is as good at catching faults as its least protected sensor.

![Algorithm](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web19x.svg)

Algorithm [9.1] collects the computation; placement.placement_criteria implements it, and SensorPlacementProblem turns a selection of the criteria into an objective vector to be minimised. The rest of the chapter uses these numbers to choose sensors, starting where the classical literature started: with the smallest networks that still compute every flow.

### 9.2 Minimum observable networks: structure first

A network with d=n−rank ⁡A degrees of freedom needs at least d sensors to be observable, and a set of exactly d sensors is observable when the measured coordinates determine z. In graph terms, every such set is the complement of a spanning tree of the process graph: the unmeasured streams must form a tree, since an unmeasured cycle would be unobservable (section [3.4](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-280003.4)). Narasimhan and Jordache illustrate the design of minimal networks on a simplified ammonia plant (fig. [9.1]): five units, eight streams, three degrees of freedom [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999), ch. 10]. Fresh feed F1 and the recycle F7 are mixed in N1, the reactor N2 and the unit N3 follow in series, N4 separates the product F6, and N5 splits the remaining flow F5 into the recycle F7 and the purge F8. The structure is reconstructed from the constraint matrix, spanning trees and cutsets given in the book.



Example 9.1 Minimum observable networks of an ammonia plant

Task. Find all sets of three flow meters that make the eight flows of the ammonia plant observable; among them, the sets that minimise the sum of the estimation variances when every meter has unit variance, and the cheapest set for the sensor costs of the original example (2.5, 4.0, 3.5, 3.0, 1.0, 2.0, 2.0 and 1.5 for F1–F8).

Computation. The problem object evaluates algorithm [9.1] for every set of the requested size:

```
from datareconciliation.placement import SensorPlacementProblem

net, cost = ammonia_flowsheet()
A, names = net.incidence(), net.stream_names
problem = SensorPlacementProblem(A=A, cost=cost.to_numpy())
sets = problem.enumerate(min_size=3, max_size=3)
obs = sets[sets["observable"]].copy()
obs["meters"] = [" ".join(names[i] for i in s) for s in obs["sensors"]]
print(f"sets of three meters: {len(sets)}, observable: {len(obs)}")
obs["trace"] = obs["trace"].round(6)
best = obs[obs["trace"] == obs["trace"].min()]
print(f"smallest sum of variances: {obs[’trace’].min():.2f}")
print(best["meters"].to_list())
cheap = obs.loc[obs["cost"].idxmin()]
print(f"cheapest: {cheap[’meters’]}, cost {cheap[’cost’]:.1f}")

```

Example 09_design/plot_04_ammonia:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_04_ammonia.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_04_ammonia.ipynb)

What we see. Of the 56 sets of three meters only 32 are observable; the others leave an unmeasured cycle. Six sets reach the smallest sum of variances, 11: F1 F2 F6, F1 F3 F6, F1 F4 F6, F2 F5 F7, F3 F5 F7 and F4 F5 F7 — exactly the six optima of Example 10-2 of Narasimhan and Jordache. The cheapest observable set, F5 F6 F8 at a cost of 4.5, is the one that their Gaussian-elimination procedure (Example 10-5, after Madron and Veverka [[60](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@madron1992)]) and Kruskal’s maximum-weight spanning tree (Example 10-8) find: the expensive streams F2, F3, F4, F1 and F7 form the tree and stay unmeasured. It is not precise: its sum of variances is 13 (fig. [9.1]).

![Figure 9.1](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/09_design/plot_04_ammonia_1.png)

Figure 9.1. Left: the simplified ammonia plant of Narasimhan and Jordache with the cheapest observable design, meters on F5, F6 and F8. Right: cost against the sum of the estimation variances for the 32 observable sets of three meters; the six most precise sets (blue) all cost more than the cheapest one (orange).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_04_ammonia.ipynb)[Example `plot_04_ammonia.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_04_ammonia.html)

Lesson. Structure comes first: half of the candidate sets are excluded by the graph alone, before any precision is computed. Among the rest, cost and precision pull in different directions even in the smallest networks — a single criterion hides the trade-off that the engineer has to make.

A minimal network computes everything and checks nothing. Every one of its measurements is nonredundant: a failing meter shifts the computed flows without leaving a trace in the balances. The next step is therefore to add sensors, and to see what each addition buys.

### 9.3 Redundancy, estimability and fault detection

Adding a sensor to an observable network reduces the variances and adds one independent check. Kretsovalis and Mah derived rank-one update formulas for the change of the sum of variances when a sensor is added or deleted [[63](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kretsovalis1987accuracy)]; with ([9.2]) the update is simply the change of F by one rank-one term njnjT∕σj2, where njT is the row of N of the new sensor. Their greedy algorithms add the sensors one at a time, each time the one that reduces the variance most. Precision, however, is not the only thing that redundancy buys, and the next example measures the others too.



Example 9.2 What an added meter buys

Task. Start from the optimal minimal design F2 F5 F7 of the ammonia plant and add one, two and three meters. For each number, find the additions that reduce the sum of variances J most, and report the degree of redundancy, the smallest degree of estimability over the eight flows, and the smallest power of the measurement test for a bias of three standard deviations.

Computation.

```
from datareconciliation.placement import (degree_of_estimability,
                                          detection_power,
                                          placement_criteria)

net, _ = ammonia_flowsheet()
A, names = net.incidence(), net.stream_names
sigma = np.ones(8)
base = [names.index(s) for s in ("F2", "F5", "F7")]
rest = [j for j in range(8) if j not in base]
J0 = placement_criteria(A, np.isin(range(8), base), sigma)["trace"]
rows = 
for k in (0, 1, 2, 3):
    for extra in itertools.combinations(rest, k):
        q = np.isin(range(8), base + list(extra))
        c = placement_criteria(A, q, sigma)
        est = min(degree_of_estimability(A, q, j) for j in range(8))
        rows.append({"added": " ".join(names[i] for i in extra) or "-",
                     "k": k, "change of J": c["trace"] - J0,
                     "redundancy": c["redundancy"], "estimability": est,
                     "min power": c["min_power"]})
tab = pd.DataFrame(rows)
best = tab.loc[tab.groupby("k")["change of J"].idxmin()]
print(f"J of the minimal design: {J0:.2f}")
print(best.round(2).to_string(index=False))

```

Example 09_design/plot_05_redundancy:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_05_redundancy.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_05_redundancy.ipynb)

What we see. The reductions of J reproduce Examples 10-3 and 10-4 of Narasimhan and Jordache: −3.33 for one added meter (F1, or equally F6), −6.00 for F1 and F6, and −7.00 for F1, F6 and F8, the best three additions. The other columns tell more. With one added meter the network has one check, but the smallest estimability is still 1: F5 remains nonredundant, a single failure of its meter makes the flows of the loop unobservable, and its bias cannot be detected (power 0, fig. [9.2]). With two additions every flow survives the loss of any one meter; with three, of any two. Even then the power for a 3-sigma bias is only 0.31 per meter: with unit variances everywhere, each meter is checked by others that are no more precise than itself.

![Figure 9.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/09_design/plot_05_redundancy_1.png)

Figure 9.2. Probability that the measurement test detects a bias of three standard deviations in each meter, for the minimal design plus F1 (grey) and plus F1, F6 and F8 (blue). Unmeasured streams have no bar; F5 is measured in both designs but nonredundant in the first, so its bias cannot be detected.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_05_redundancy.ipynb)[Example `plot_05_redundancy.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_05_redundancy.html)

Lesson. The sum of variances improves smoothly with every meter; estimability and detectability improve in steps, and only when the new meter closes a balance around the weak spot. A design for fault detection has to look at the least protected sensor, not at the average.

### 9.4 The Pareto front of cost and precision

When the network is small, every set can be evaluated and the Pareto front read off directly. The teaching plant has seven streams and therefore 27=128 meter sets. Its key variables are the product F4 and the purge F7, the loss of the plant; a meter on a stream crossing the plant boundary costs one unit, a meter inside the recycle loop, which needs a larger and hotter installation, 1.5 units.



Example 9.3 Cost against precision on the teaching plant

Task. Evaluate all 128 meter sets of the teaching plant, keep those that make F4 and F7 observable, and extract the sets that no other set beats both in cost and in the worst standard deviation of the two key variables. The meter uncertainties (1.5, 2.5, 2.5, 1.2, 1.8, 1.6 and 0.4kg∕h) and the costs are assumptions of the example.

Computation.

```
net, x = teaching_plant()
B, names = net.incidence(), net.stream_names
sigma = np.array(
    [1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4]
)  # meter on each stream
cost = np.array(
    [1.0, 1.5, 1.5, 1.0, 1.5, 1.5, 1.0]
)  # boundary 1, inside the loop 1.5
key = [names.index("F4"), names.index("F7")]
sets = enumerate_sensor_sets(B, sigma, key=key, cost=cost)
front = pareto_front(sets, cost="cost", quality="max_sd_key")
front["meters"] = [
    ", ".join(names[i] for i in s) for s in front["sensors"]
]
front["equivalent sets"] = [
    len(equivalent_sets(B, [names[i] for i in s], names))
    for s in front["sensors"]
]
print("observable sets:", len(sets))
cols = ["meters", "cost", "max_sd_key", "n_redundant", "equivalent sets"]
print(front[cols].round(3).to_string(index=False))

```

Example 09_design/plot_01_pareto:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_01_pareto.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_01_pareto.ipynb)

What we see. Ninety sets are observable, five lie on the front (fig. [9.3]), and the front reads like a design narrative. The cheapest design measures the two key variables directly: cost 2, worst standard deviation 1.2kg∕h (the uncertainty of the product meter), and no redundancy. Adding the fresh-feed meter for one more unit closes the overall balance F1 = F4 + F7: all three meters become redundant, the worst standard deviation drops to 0.95kg∕h, and gross errors become detectable, although not locatable, since the three meters form one equivalent set. Every further step costs more and gains less; the fully instrumented plant, at 4.5 times the cost of the cheapest design, improves the precision by 27 percent, but it is the only design on the front without an equivalent set.

![Figure 9.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/09_design/plot_01_pareto_1.png)

Figure 9.3. All observable meter sets of the teaching plant: cost against the worst standard deviation of the product F4 and the purge F7 (grey), and the Pareto front (blue) of the sets that no other set beats in both.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_01_pareto.ipynb)[Example `plot_01_pareto.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_01_pareto.html)

Lesson. Where to stop on the front is an engineering decision, not a mathematical one; the front is the information needed to make it. The structural columns — redundancy and equivalent sets — change the value of a design as much as its precision does.

### 9.5 Heuristics and multi-objective metaheuristics

Exhaustive search grows as 2n. The steam network already has 65 536 sets, and plant-wide networks have hundreds of streams. Two families of methods take over: greedy heuristics, which build one good design, and metaheuristics, which search for the whole front.

Greedy placement.Forward selection starts from no meters and adds, one at a time, the meter that improves the design most per unit cost; while the key variables are not yet observable, it ranks candidates by the number of variables they make estimable. Backward elimination starts from the fully instrumented network and removes, one at a time, the meter whose loss increases the uncertainty least.



Example 9.4 Greedy placement on the steam network

Task. Compare forward selection and backward elimination on the steam network, for the mean standard deviation of all sixteen flows, with 300 random sets of every size. The meters have an uncertainty of 2.5 percent of the flow, at least 0.5t∕h.

Computation.

```
net, x = steam_network()
B, names = net.incidence(), net.stream_names
sigma = (0.025 * x).clip(lower=0.5).to_numpy()
steps = greedy_placement(B, sigma)
back = backward_elimination(B, sigma)
fwd = steps.set_index("n_sensors")["mean_sd_key"].rename("forward")
bwd = back.set_index("n_sensors")["mean_sd_key"].rename("backward")
cmp_ = fwd.to_frame().join(bwd)
print(cmp_.loc[7:].round(3).T.to_string())
seven = back.set_index("n_sensors").loc[7, "sensors"]
print("backward design with 7 meters:", [names[i] for i in seven])

```

Example 09_design/plot_02_greedy:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_02_greedy.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_02_greedy.ipynb)

What we see. The network has seven degrees of freedom, so seven meters are the minimum. Forward selection reaches observability with a poor design: its first six meters were chosen only to make variables estimable, and with seven meters its mean standard deviation is 1.95t∕h, worse than the best of the random sets (1.31t∕h). Backward elimination is at least as good as the best of 300 random sets at every size from 7 to 16 meters, and with seven meters it finds the same design as the best random one (fig. [9.4]).

![Figure 9.4](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/09_design/plot_02_greedy_1.png)

Figure 9.4. Mean standard deviation of all sixteen steam flows for the designs of forward selection (orange) and backward elimination (blue), and for 300 random sets of each size (boxes). Seven meters are the minimum for observability.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_02_greedy.ipynb)[Example `plot_02_greedy.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_02_greedy.html)

Lesson. Precision is a smooth function of the sensor set once the network is observable, and backward elimination stays in that region; observability is a threshold, and forward selection must cross it with a criterion that says nothing about precision. The greedy sequences are also installation plans: they give the order in which to buy meters when the budget arrives in instalments.

Multi-objective metaheuristics. A greedy sequence is one path through the space of designs and optimises one objective. To find the front of several objectives at once, Dörgő and Abonyi proposed population-based and annealing metaheuristics, with the criteria of algorithm [9.1] as objectives and observability of the key variables as a constraint [[61](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@dorgo2019)]. A design is a binary chromosome q; the three methods used here differ in how they select and how they keep the good designs.

NSGA-II

Deb and co-workers sort the population into non-dominated fronts, prefer designs of better fronts and, within a front, those in less crowded regions of the objective space, and keep the best designs of parents and children together (elitism) [[64](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@deb2002)]. An unobservable design loses against every observable one (constraint domination).

MOGA

Fonseca and Fleming rank each design by the number of designs that dominate it, share the fitness among designs that are close in the objective space so that the population spreads along the front, and replace the population by the children; the non-dominated designs are kept in an archive [[65](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@fonseca1993)].

Multi-objective simulated annealing

A single design walks by flipping one sensor at a time; a move that the current design does not dominate is accepted, a worse one with a probability exp ⁡(−Δ∕T) that falls with the temperature T [[66](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kirkpatrick1983)], and every accepted design is offered to an archive of non-dominated designs, from which the walk restarts to spread along the front [[67](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@suppapitnarm2000)].

![Algorithm](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web20x.svg)



Example 9.5 Three metaheuristics against the exact front

Task. Find the front of cost against the sum of the variances of the sixteen steam flows with NSGA-II, MOGA and multi-objective simulated annealing, each with a budget of roughly 800–1500 evaluated designs, and judge them against the exact front from all 65 536 sets. The sensor costs grow with the square root of the flow, a stand-in for the pipe diameter; costs and uncertainties are assumptions of the example. The quality of a front is its hypervolume — the area that it dominates up to a reference point — as a share of the hypervolume of the exact front, averaged over five runs.

Computation.

```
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
    share = 
    for seed in range(5):
        prob = SensorPlacementProblem(A=A, sigma=sigma, cost=cost,
                                      objectives=objectives)
        res = algo(prob, seed=seed, ref=ref, **kw)
        share.append(hypervolume_2d(res.F, ref) / hv_exact)
        runs.setdefault(name, res)
    print(f"{name:8s} evaluations {res.n_evaluations:5d}, hypervolume "
          f"{np.mean(share):.4f} (min {np.min(share):.4f} of 5 runs)")

```

Example 09_design/plot_06_metaheuristics:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_06_metaheuristics.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_06_metaheuristics.ipynb)

What we see. Of the 65 536 sets, 27 594 are observable and 27 form the exact front. NSGA-II finds the complete front in every one of the five runs after about 1070 evaluations, less than 2 percent of the sets. MOGA reaches 99.7 percent of the exact hypervolume on average (98.9 percent in its worst run) with about 1500 evaluations. Simulated annealing, a single walk with restarts, reaches 91.9 percent on average and only 80.5 percent in its worst run: it finds the middle of the front well but rarely reaches its expensive end (fig. [9.5]).

![Figure 9.5](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/09_design/plot_06_metaheuristics_1.png)

Figure 9.5. Left: all observable sensor sets of the steam network (grey), the exact Pareto front (black) and the fronts found by one run of each method. Right: share of the exact hypervolume against the number of evaluated designs for the same runs; NSGA-II reaches the exact front first.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_06_metaheuristics.ipynb)[Example `plot_06_metaheuristics.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_06_metaheuristics.html)

Lesson. Population-based methods with elitism are the method of choice when the front, not a single design, is wanted; they find it with a small fraction of the evaluations that enumeration needs. A metaheuristic gives no proof of optimality, so wherever the network is small enough, the enumeration of a reduced problem is the check.

### 9.6 Several operating regimes and local linear models

The precision of a sensor set depends on the operating point whenever the uncertainty of the meters depends on their reading, as it does for most instruments, and whenever the model is nonlinear and its linearisation changes with the state. A design that is optimal in one regime can then be poor in another. Dörgő, Haragovics and Abonyi proposed to describe the process by an operating-regime model — a set of local linear models, one for each regime — to evaluate every candidate set with each of them, and to optimise a worst-case or multi-objective criterion [[61](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@dorgo2019)]. In the package a SensorPlacementProblem accepts a list of local models through regimes and judges each criterion by its worst regime.



Example 9.6 The purge of the teaching plant in two regimes

Task. The teaching plant runs in normal operation (recycle 80kg∕h, purge 8kg∕h) and in a high-recycle regime used for off-specification feed (recycle 240kg∕h, purge 30kg∕h). All meters have a 2 percent uncertainty, and the purge cannot be metered: it must be computed from three meters on the other streams. Find the best three meters for each regime and for the worst case.

Computation.

```
net, x_normal = teaching_plant()
B, names = net.incidence(), net.stream_names
x_high = pd.Series(
    {
        "F1": 100.0,
        "F2": 340.0,
        "F3": 340.0,
        "F4": 70.0,
        "F5": 270.0,
        "F6": 240.0,
        "F7": 30.0,
    }
)
assert net.is_consistent(x_high.to_numpy())
sig = {
    "normal": 0.02 * x_normal.to_numpy(),
    "high recycle": 0.02 * x_high.to_numpy(),
}
key = [names.index("F7")]
rows = 
for s in itertools.combinations(range(6), 3):  # no meter on F7 itself
    sd = {
        r: evaluate_sensor_set(B, s, sg, key=key)["max_sd_key"]
        for r, sg in sig.items()
    }
    rows.append(
        {
            "meters": ", ".join(names[i] for i in s),
            **sd,
            "worst case": max(sd.values()),
        }
    )
df = pd.DataFrame(rows)
df = df[np.isfinite(df["worst case"])]
for crit in ["normal", "high recycle", "worst case"]:
    best = df.loc[df[crit].idxmin()]
    print(
        f"best for {crit:12s}: {best[’meters’]:16s}  sd(F7) normal "
        f"{best[’normal’]:.2f}, "
        f"high recycle {best[’high recycle’]:.2f} kg/h"
    )

```

Example 09_design/plot_03_regimes:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_03_regimes.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_03_regimes.ipynb)

What we see. In normal operation the best design computes the purge from the bottoms and the recycle, F7 = F5 − F6, with a standard deviation of 2.38kg∕h. In the high-recycle regime the same design is three times worse, 7.22kg∕h, because the two large flows of the loop are subtracted and their 2-percent errors are large. Computing the purge from the plant boundary, F7 = F1 − F4, is slightly worse in normal operation (2.72kg∕h) but stays good in the high-recycle regime (2.44kg∕h), and it is the worst-case optimum.

Lesson. Differences of large flows are poor estimates of small ones, and which flows are large depends on the regime.

Mass balances are linear, and in the example only the uncertainties changed with the regime. Energy balances multiply flows by temperatures, so the model itself changes: linearised at the operating point x0, the balances f(x)=0 become the local linear model J(x0)Δx=0 with the Jacobian J, and the design machinery of the linear case applies to each regime separately.



Example 9.7 A heat exchanger network in two regimes

Task. A hot oil stream FH is split between two exchangers that heat the water streams FC1 and FC2, and mixed again (fig. [9.6]). Four balances — the split, the two exchanger duties and the mixing enthalpy — connect thirteen flows and temperatures. Regime 1 is normal operation, regime 2 a high-throughput operation in which most of the oil passes the second exchanger. Flow meters cost 3 (5 on the hot oil), thermocouples 0.5; flows are measured within 2 percent, temperatures within 0.5K. Every variable is scaled by the standard deviation of its own sensor, so the precision objective counts in units of one direct measurement. Compare the best design for regime 1 with the best design for both regimes. The operating points and the sensor data are assumptions of the example.

![Figure 9.6](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web21x.svg)

Figure 9.6. The heat exchanger network of the example: the hot oil (blue) is split between the exchangers E1 and E2 and mixed again; each exchanger heats a water stream (red). All thirteen flows and temperatures are candidates for a sensor.

Computation. The Jacobians of the balances at the two operating points are the local models; the worst-case problem receives both:

```
from datareconciliation.placement import SensorPlacementProblem, nondominated

names = ["FH", "FH1", "FH2", "TH", "TH1", "TH2", "THm",
         "FC1", "TC1i", "TC1o", "FC2", "TC2i", "TC2o"]
CPH, CPC = 2.5, 4.18                         # kJ/(kg K): oil, water


def balances(v):
    FH, FH1, FH2, TH, TH1, TH2, THm, FC1, T1i, T1o, FC2, T2i, T2o = v
    return np.array([FH - FH1 - FH2,
                     FH1 * CPH * (TH - TH1) - FC1 * CPC * (T1o - T1i),
                     FH2 * CPH * (TH - TH2) - FC2 * CPC * (T2o - T2i),
                     FH * THm - FH1 * TH1 - FH2 * TH2])


def operating_point(FH1, FH2, TH, TH1, TH2, FC1, T1i, FC2, T2i):
    T1o = T1i + FH1 * CPH * (TH - TH1) / (FC1 * CPC)
    T2o = T2i + FH2 * CPH * (TH - TH2) / (FC2 * CPC)
    THm = (FH1 * TH1 + FH2 * TH2) / (FH1 + FH2)
    return np.array([FH1 + FH2, FH1, FH2, TH, TH1, TH2, THm,
                     FC1, T1i, T1o, FC2, T2i, T2o])


x1 = operating_point(6, 4, 180, 100, 110, 8, 20, 5, 25)    # regime 1
x2 = operating_point(5, 9, 170, 95, 120, 8, 30, 7, 25)     # regime 2
is_flow = np.array([n.startswith("F") for n in names])
sigma = np.where(is_flow, 0.02 * x1, 0.5)
cost = np.where(is_flow, 3.0, 0.5)
cost[:3] = 5.0                                              # hot-oil meters
# local linear models in variables scaled by their sensor’s sigma
J1 = numerical_jacobian(balances, x1) * sigma
J2 = numerical_jacobian(balances, x2) * sigma
ones = np.ones(len(names))
common = dict(sigma=ones, cost=cost, objectives=("cost", "trace"))
designs = {"regime 1": SensorPlacementProblem(A=J1, **common),
           "regime 2": SensorPlacementProblem(A=J2, **common),
           "worst case": SensorPlacementProblem(regimes=[J1, J2], **common)}
tables = {k: p.enumerate() for k, p in designs.items()}
for k, t in tables.items():
    t = t[t["observable"]]
    F = t[["cost", "trace"]].to_numpy()
    print(f"{k:10s}: {len(t)} observable sets, {nondominated(F).sum()} on front")
# designs optimal for regime 1 alone, judged in the worst regime
t1, tw = tables["regime 1"], tables["worst case"].set_index("sensors")
f1 = t1[t1["observable"]]
f1 = f1[nondominated(f1[["cost", "trace"]].to_numpy())]
loss = tw.loc[f1["sensors"], "trace"].to_numpy() / f1["trace"].to_numpy()
print(f"regime-1 optima in the worst regime: variance x{loss.min():.2f} "
      f"to x{loss.max():.2f}")

```

Example 09_design/plot_08_hen:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_08_hen.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_08_hen.ipynb)

The best designs within a budget of 15:

```
budget = 15.0
t1i = tables["regime 1"].set_index("sensors")
for k in ("regime 1", "worst case"):
    t = tables[k][tables[k]["observable"] & (tables[k]["cost"] <= budget)]
    b = t.loc[t["trace"].idxmin()]
    s = b["sensors"]
    print(f"best within cost {budget:.0f}, designed for {k}: "
          f"{’ ’.join(names[i] for i in s)}")
    print(f"    trace in regime 1 {t1i.loc[[s], ’trace’].iloc[0]:.2f}, "
          f"worst case {tw.loc[[s], ’trace’].iloc[0]:.2f}")

```

Example 09_design/plot_08_hen:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_08_hen.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_08_hen.ipynb)

What we see. The network has nine degrees of freedom; 590 of the 8192 sensor sets are observable. Judged in the worse of the two regimes, the designs on the front of regime 1 lose up to a factor 1.67 in the sum of variances. Within a budget of 15 the best design for regime 1 measures the oil flow FH1 to the first exchanger: its sum of scaled variances is 11.91 in regime 1 but 18.48 in the worse regime. The robust design measures FH2 instead, which carries most of the oil in regime 2: 12.07 in both regimes (fig. [9.7]).

![Figure 9.7](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/09_design/plot_08_hen_1.png)

Figure 9.7. Cost against the worst-case sum of scaled variances for the heat exchanger network: all observable sets (grey), the front designed for both regimes (blue), and the front designed for regime 1 alone, evaluated in the worse regime (orange). Designs that are optimal for one regime can lie far above the robust front.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_08_hen.ipynb)[Example `plot_08_hen.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_08_hen.html)

Lesson. With bilinear balances the value of a sensor depends on the operating point through the local model. A design for one regime is a bet on that regime; the worst case over local models removes the bet at a small price in the nominal regime.

### 9.7 Application: activity-time monitoring on an assembly line

Balances are not only about mass and energy. On an assembly line, the time a product spends at a workstation is the sum of the times of its activities, and the lead time of the line is the sum of the station and transfer times. Ruppert and Abonyi used such time balances in a software sensor that reconciles the activity times measured by different sources — operator terminals, PLC time stamps, RFID gates, the manufacturing execution system — and detects activities that deviate from their standard [[68](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@ruppert2018)]. The sources differ in precision and cost, and the placement question is the same as for flow meters: which times should be measured so that every activity time is estimated precisely and a faulty source is caught?



Example 9.8 Sensors for activity-time monitoring

Task. A line has four stations with two activities each: sixteen times (eight activities aki, four station times ck, three transfer times and the lead time L) and five time balances. Activity times from instrumented tools or cameras have a standard deviation of 1.5s and cost 3, station times from PLC time stamps 0.5s and 1, transfer times from RFID gates 1s and 1.5, the lead time from the MES 2s and 0.5. Find the front of three objectives: cost, the sum of the variances of the eight activity times, and the smallest power of the measurement test for an error of 8s in one source (a missed scan or a clock offset). The line and its data are simulated.

Computation.

```
from datareconciliation.placement import (SensorPlacementProblem,
                                          nondominated, nsga2)

act = [f"a{k}{i}" for k in range(1, 5) for i in (1, 2)]    # activities
names = act + ["c1", "c2", "c3", "c4", "t12", "t23", "t34", "L"]
n = len(names)
A = np.zeros((5, n))
for k in range(4):                     # station time = sum of activities
    A[k, names.index(f"c{k + 1}")] = 1
    A[k, [names.index(f"a{k + 1}1"), names.index(f"a{k + 1}2")]] = -1
A[4, names.index("L")] = 1             # lead time = stations + transfers
for v in ["c1", "c2", "c3", "c4", "t12", "t23", "t34"]:
    A[4, names.index(v)] = -1
sigma = np.r_[np.full(8, 1.5), np.full(4, 0.5), np.full(3, 1.0), 2.0]
cost = np.r_[np.full(8, 3.0), np.full(4, 1.0), np.full(3, 1.5), 0.5]
problem = SensorPlacementProblem(A=A, sigma=sigma, cost=cost,
                                 key=list(range(8)),
                                 objectives=("cost", "trace", "-min_power"),
                                 bias=8.0, absolute=True)
res = nsga2(problem, pop_size=60, generations=80, seed=0)
front = res.to_frame(problem)
front["min_power"] = -front.pop("-min_power")
front["sensors"] = [" ".join(names[i] for i in s) for s in front["sensors"]]
print(f"designs on the front: {len(front)}, "
      f"evaluated: {res.n_evaluations} of {2 ** n}")
cheap = front[front["min_power"] >= 0.5].sort_values("cost").iloc[0]
print(f"cheapest design with power >= 0.5: cost {cheap[’cost’]:.1f}, "
      f"trace {cheap[’trace’]:.2f} s^2, power {cheap[’min_power’]:.2f}")
print("  sensors:", cheap["sensors"])

```

Example 09_design/plot_07_activity_time:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_07_activity_time.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_07_activity_time.ipynb)

What we see. NSGA-II finds ten designs after evaluating 1843 of the 65 536 sets; complete enumeration confirms that these are exactly the ten designs of the front. Eight cheap designs compute the activity times precisely enough but cannot catch a faulty source: some activity or station time is always nonredundant (fig. [9.8]). The cheapest design with a power of at least 0.5 measures all eight activities and the four station times (cost 28): every station balance ck=ak1+ak2 is then closed, the sum of the activity variances is 9.47s2, and an 8-second error in any source is detected with probability 0.79. Adding the transfer and lead times improves the precision only marginally (9.46s2) and lowers the smallest power to 0.46, because the lead-time balance adds sensors that are checked weakly.

![Figure 9.8](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/09_design/plot_07_activity_time_1.png)

Figure 9.8. The Pareto front of the assembly-line example projected on cost and the sum of the variances of the activity times; the colour is the smallest power of the measurement test for an 8-second error. Only the designs that close every station balance can detect a faulty time source.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/09_design/plot_07_activity_time.ipynb)[Example `plot_07_activity_time.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_07_activity_time.html)

Lesson. The smallest power is not monotone in the number of sensors: a sensor that is weakly checked lowers the detection capability of the whole network. When fault detection matters, the third objective changes the answer.

The same design questions arise for the inputs of a soft sensor. A soft sensor predicts a quality from measured process variables, and both its accuracy and the possibility of checking its inputs depend on which variables are measured and how redundant they are. The companion book Soft Sensors in Python ([https://complexsystemsintelligence.github.io/pysoftsensor/](https://complexsystemsintelligence.github.io/pysoftsensor/)) builds its chapter on input selection and sensor placement on the criteria and the algorithms of this chapter, and develops the activity-time software sensor of Ruppert and Abonyi further; chapter [15](https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html#x19-13100015) of this book shows how the reconciled inputs propagate into the prediction.

In a nutshell: Designing measurement networks

1.
Fix the key variables, the candidate sensors with their uncertainty and cost, and the operating regimes; linearise nonlinear balances in every regime.

2.
Evaluate a candidate set by algorithm [9.1]: observability and degree of redundancy from a QR decomposition, A-, D- or E-optimality from the information matrix, the power of the measurement test of its least protected sensor, the degree of estimability against sensor failures.

3.
Small networks: enumerate and read off the Pareto front. Large networks: backward elimination for one design, NSGA-II for the front; check a metaheuristic by enumeration on a reduced problem.

4.
Judge every candidate in every regime and choose from the worst-case front.

Where we go next. Part III connects reconciliation with modelling. The first connection is the oldest: the constraints often contain parameters — heat-transfer coefficients, efficiencies, splits — that are themselves unknown, and chapter [10](https://complexsystemsintelligence.github.io/datareconciliation/book/10-reconciliation-and-parameter-estimation.html#x14-9800010) estimates them together with the reconciled values.
