# 3 From flowsheet to equations: process models as graphs

> Reconciliation needs the laws that the true values obey, written as equations. For flow networks these equations follow mechanically from the flowsheet: the flowsheet is a graph, the graph has an incidence matrix, and the…

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html

## Chapter 3
From flowsheet to equations: process models as graphs

Reconciliation needs the laws that the true values obey, written as equations. For flow networks these equations follow mechanically from the flowsheet: the flowsheet is a graph, the graph has an incidence matrix, and the incidence matrix is the coefficient matrix of the balances. This chapter makes each step explicit on the teaching plant that runs through the book, fixes the notation used in every later chapter, and then asks the two structural questions that decide what reconciliation can achieve before a single value is measured: which unmeasured quantities can be computed, and which measured quantities can be checked. The answers, observability and redundancy, are shown meter by meter.

| Question | Which equations link the variables, which variables can be computed, and which measurements can be checked? |
|---|---|
| Given | A flowsheet (or P&I diagram) and the list of measured streams |
| Assumptions | Steady state; the model of every unit is a balance |
| Result | The incidence matrixB, its partition into measured and unmeasured columns, the class of every variable |
| In the package | FlowNetwork, classify, classify_graph, equivalent_sets |
|  |

### 3.1 The teaching plant

Figure [3.1] shows the plant that serves as the running example of the book. A fresh feed F1 is mixed in M1 with a recycle F6; the reactor feed F2 enters the reactor R1, where a reactant A is partly converted into a product B; the reactor effluent F3 is separated in S1 into an overhead product F4 and a bottom stream F5; the splitter SP1 returns most of the bottoms as the recycle F6 and removes the rest as a purge F7, which keeps inerts from accumulating in the loop. The figure gives the true flows that the examples use. They close every balance exactly: 100kg∕h of fresh feed leave as 92kg∕h of product and 8kg∕h of purge, while 80kg∕h circulate in the loop.

![Figure 3.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web3x.svg)

Figure 3.1. The teaching plant: mixer M1, reactor R1, separator S1 and splitter SP1, with seven streams and their true flows in kg/h. The plant is small enough to follow every number by hand and has the feature that makes real plants interesting: a recycle loop.

Small as it is, the plant has the features that make real reconciliation problems hard. The recycle means that the flows inside the loop cannot be computed from the flows that cross the plant boundary. The reactor changes the composition, so its component balances contain a reaction term. The separator has two outlets whose split is not known in advance. Later chapters add the compositions (chapter [5](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-470005)), the temperatures (chapter [5](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-470005)) and the dynamics (chapter [7](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-740007)); this chapter needs only the flows.

### 3.2 From flowsheet to graph

A flowsheet becomes a directed graph G=(V,E) by two rules. Every process unit for which a balance is written becomes a node; every stream becomes an edge from the unit it leaves to the unit it enters. Streams that cross the plant boundary need an end, so one extra node, the environment, is added: it is the source of every feed and the sink of every product. Figure [3.2] shows the graph of the teaching plant.

![Figure 3.2](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web4x.svg)

Figure 3.2. The graph of the teaching plant. Units are nodes, streams are directed edges, and the environment node ENV closes the feed and the product streams. Every cycle of this graph, the recycle loop M1–R1–S1–SP1 and the paths through ENV, is a structure that the classification rules of section [3.5]look for.

The choice of the nodes is a modelling decision. A node is a control volume: a region of the plant around which a balance is written. It can be one vessel, a group of vessels whose internal streams are not of interest, or a single tee of piping. Grouping nodes removes the streams between them from the model and removes their balances too; it never adds information. Splitting a node adds a balance only if the new internal stream is a variable of interest. The rule of thumb is to place a node wherever a measured stream meets another stream.

### 3.3 From graph to equations

The steady-state total mass balance of a unit says that what enters it leaves it. For the mixer, F1+F6−F2=0. Writing such a balance for every unit except the environment and collecting the coefficients gives the incidence matrixB∈{−1,0,1}m×n of the graph: row i belongs to unit i, column j to stream j, and

| Bij={+1stream jenters unit i,−1stream jleaves unit i, | (3.1) |
|---|---|

For the teaching plant, with the streams in the order F1–F7,

| B=(![Diagram](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web5x.svg)),Bx=0. | (3.2) |
|---|---|

Each column has at most one +1 and one −1, because a stream leaves one node and enters one; a feed or a product has only one non-zero entry, because its other end is the environment, whose row is left out. The row of the environment would be minus the sum of the other rows: it is the overall balance of the plant, F1 = F4 + F7, and adds no information.



Example 3.1 The incidence matrix of the teaching plant

Task. Build the incidence matrix of the teaching plant from its flowsheet, check its rank, and verify that the true flows of the benchmark close every balance.

Computation.

```
net, x_true = teaching_plant()
B = net.incidence()
print(
    pd.DataFrame(B, index=net.unit_names, columns=net.stream_names).astype(
        int
    )
)
print(
    "rank:",
    np.linalg.matrix_rank(B),
    " degrees of freedom:",
    net.n_streams - np.linalg.matrix_rank(B),
)
print("true flows close every balance:", np.allclose(B @ x_true, 0))

```

Example 03_models/plot_01_incidence:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_01_incidence.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/03_models/plot_01_incidence.ipynb)

What we see. The package returns the matrix ([3.2]), with rank 4 and three degrees of freedom, and the true flows satisfy Bx=0. The rank of the incidence matrix of a connected graph is the number of nodes minus one [[22](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@mah1990)]; with the environment row removed, the m balances are independent. The teaching plant has m=4 independent balances and n=7 flows, so n−m=3 flows are free: three flows, if chosen well, determine all the others. This number is the degree of freedom of the network; every measurement beyond it adds redundancy, as long as it is placed where the balances can use it.

Lesson. The degrees of freedom are fixed by the graph alone: n streams minus the number of independent balances. Every meter beyond them can add redundancy, but only where a balance can use it.

Beyond the total mass. The total mass balance is linear in the flows. The balances of the components and of the energy are not: the flow of component k in stream j is Fjwjk, the product of a flow and a mass fraction, and the enthalpy flow is Fjhj(Tj). These products make component and energy balances bilinear, and chapter [5](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-470005) treats them. A reaction adds a term to the component balances of the reactor: with the extent ξ of the reaction A → B,

| F2w2A−F3w3A−ξ=0,F2w2B−F3w3B+ξ=0, | (3.3) |
|---|---|

and the total mass balance stays as it was, because the reaction conserves mass. Splitters add their own constraints: the outlets of a splitter have the composition and the temperature of its inlet. All these equations have the same structure as ([3.2]) with respect to the streams, which is why the graph remains the backbone of the model.

### 3.4 Measured and unmeasured variables

In a real plant only some streams carry a meter. Splitting the columns of B into the measured ones, Ax, and the unmeasured ones, Au, and the flows accordingly into the measured x and the unmeasured u, the balances read

| Axx+Auu=c, | (3.4) |
|---|---|

with c=0 for pure flow balances; c collects known terms such as a fixed feed or a known reaction rate. This is the form of the constraints used throughout the book. Two questions now arise, and they can be answered from the structure of Ax and Au alone, without any measured value.

Definition 3.1 (Observability). An unmeasured variable uj is observable if its value is uniquely determined by the constraints ([3.4]) and the values of the measured variables; otherwise it is unobservable.

Definition 3.2 (Redundancy). A measured variable xj is redundant if it would remain observable when its own measurement were removed; otherwise it is nonredundant (or just measured).

A redundant measurement can be checked against the others and corrected by reconciliation; a nonredundant one cannot be corrected, because nothing else carries information about it, and its reconciled value equals its measured value. This holds for independent measurement errors; when the error of a nonredundant meter is correlated with that of a redundant one, the adjustment of the latter carries information about it and it moves as well (section [4.2](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-380004.2)). An unobservable variable cannot be estimated at all, however precise the measurements. The classes depend on which streams are measured, and they are the first thing to establish in any reconciliation project: a reconciliation that adjusts no measurement and computes no unmeasured flow is not worth running.

### 3.5 Classification by graph rules

For flow networks, two rules on the graph give the classes without any algebra [[22](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@mah1990), [23](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@vaclavek1969)].

Rule 1.
Delete the measured streams from the graph. An unmeasured stream is unobservable if it lies on a cycle of the remaining graph, the environment node included; otherwise it is observable.

Rule 2.
Merge every pair of nodes joined by an unmeasured stream into one node. A measured stream whose two ends fall into the same merged node becomes a self-loop and is nonredundant; a measured stream that still joins two different nodes is redundant.

The reasoning behind both rules is short. Flow can circulate around a cycle of unmeasured streams without changing any balance, so the flows of such a cycle are not determined. Merging the nodes joined by unmeasured streams adds up their balances, which eliminates the unmeasured flows; the balances of the merged nodes contain only measured flows, and a measured flow takes part in such a balance exactly when its two ends are different merged nodes.

![Figure 3.3](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web6x.svg)

Figure 3.3. The graph rules for the meters F1, F2, F4 and F6. (a) The unmeasured streams F3, F5, F7 form no cycle, so all three are observable (rule 1). (b) Merging the nodes they join leaves M1 and one merged node; F1, F2 and F6 still connect two different nodes and are redundant, while F4 becomes a self-loop and is nonredundant (rule 2).

Figure [3.3] applies the rules to the meters F1, F2, F4 and F6. The unmeasured streams F3, F5 and F7 form a path, not a cycle, so all three are observable. Merging the nodes they join puts R1, S1, SP1 and the environment into one node; the measured F1, F2 and F6 still join this node with the mixer and are redundant, and the product meter F4 becomes a self-loop and is nonredundant. The result makes physical sense: the mixer balance F1 + F6 = F2 involves three measured flows and checks them, while F4 enters only balances that also contain unmeasured flows, so no combination of the balances can test it.

The algebraic counterpart of the rules works for any linear model, not only for flow networks, and is introduced with the projection of section [4.3](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-400004.3): an unmeasured variable is observable when it has a zero component in every vector of the null space of Au, and a measured variable is redundant when its column survives the projection that eliminates u [[24](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@crowe1989), [25](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@sanchez1996)]. The package implements both methods; on the teaching plant and on the steam network of section [3.7] they agree for every one of the 27 and 216 possible sets of meters.

### 3.6 Meter by meter

The classes change as meters are added, and following the change is the best way to understand them. Figure [3.4] starts with the two meters that every plant has, on the fresh feed and on the product, and adds one meter at a time.



Example 3.2 Classes of the teaching plant, meter by meter

Task. Start with the two meters that every plant has, on the fresh feed and on the product, add one meter at a time — on the recycle F6, the reactor feed F2 and the reactor effluent F3 — and classify the streams after each step, by the graph rules and by the algebra, together with the equivalent sets.

Computation.

```
net, _ = teaching_plant()
B, names = net.incidence(), net.stream_names
steps = [
    ["F1", "F4"],
    ["F1", "F4", "F6"],
    ["F1", "F4", "F6", "F2"],
    ["F1", "F4", "F6", "F2", "F3"],
]
table = {}
for meters in steps:
    c = classify(B, meters, names)
    assert c.to_dict() == classify_graph(net, meters).to_dict()
    table["+".join(meters)] = c.to_dict()
    print(
        ", ".join(meters),
        "-> equivalent sets:",
        equivalent_sets(B, meters, names),
    )
print(pd.DataFrame(table))

```

Example 03_models/plot_02_meter_by_meter:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_02_meter_by_meter.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/03_models/plot_02_meter_by_meter.ipynb)

What we see. Figure [3.4] shows the four steps; the graph rules and the algebraic classification agree at each of them.

| ![Diagram](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web7x.svg) | ![Diagram](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web8x.svg) |
|---|---|
|  |
|  |
| (a) F1, F4 | (b) + F6 |
|  |  |
| ![Diagram](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web9x.svg) | ![Diagram](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web10x.svg) |
|  |
|  |
| (c) + F2 | (d) + F3 |

![Diagram](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web11x.svg)redundant ![Diagram](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web12x.svg)nonredundant ![Diagram](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web13x.svg)observable ![Diagram](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web14x.svg)unobservable

Figure 3.4. The classes of the streams of the teaching plant as flow meters are added. (a) Feed and product only: the purge follows from the overall balance, the loop is unobservable. (b) A recycle meter makes every flow observable but none redundant. (c) A fourth meter on the reactor feed makes the three mixer streams redundant. (d) A fifth meter on the reactor effluent makes it redundant too; F1 and F6 now form an equivalent set.

 Feed and product. With F1 and F4 measured, the overall balance gives the purge, F7 = F1 − F4, so F7 is observable. The four streams of the recycle loop are not: any amount of flow could circulate in the loop without changing the two measured values. Neither measurement is redundant, because each is needed to compute F7.

 A recycle meter. Adding a meter on F6 makes the whole plant observable: the mixer gives F2 = F1 + F6, the reactor F3 = F2, the splitter F5 = F6 + F7. Three meters, three degrees of freedom: every flow is known, but nothing is known twice, so no meter can be checked. This is the situation of many plants that “close their balances” with computed flows: every number on the screen is consistent, and every number inherits the error of the meters it was computed from.

 A meter on the reactor feed. The fourth meter, on F2, measures something that could already be computed, F1 + F6. The mixer balance now contains three measured flows, and F1, F2 and F6 become redundant. F4 is still nonredundant: it is needed, with F1, to compute the purge. One redundant equation means one degree of redundancy, and all three redundant meters are in a single equation, so they form one equivalent set: a gross error in any of them produces the same imbalance of the mixer, and the tests of chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) will detect it without being able to say which meter is at fault.

 A meter on the reactor effluent. A fifth meter on F3 adds the reactor balance F2 = F3. Now there are two redundant equations, and a bias in F2 disturbs both of them while a bias in F3 disturbs only the second: the two meters can be told apart. The meters F1 and F6 still appear only in the mixer balance, with the same coefficient, and remain an equivalent set.

Lesson. Two lessons generalise. A meter adds redundancy only if it measures something the other meters already determine; and redundancy is not uniform, since a meter can be redundant and still be indistinguishable from another one. Chapter [9](https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html#x13-850009) turns these observations into a method for placing meters.

The same rules can be checked on a classical example. Narasimhan and Jordache open their monograph with a flow process that recurs throughout the gross-error literature: stream F1 is split between a heat exchanger (F2, leaving it as F4) and a bypass valve (F3, leaving it as F5), and the two branches are mixed again into F6 [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999)]. Four units, six streams, two degrees of freedom; the two branches form a cycle of the process graph.



Example 3.3 Classifying the heat exchanger with a bypass

Task. Classify the six flows for the three measurement sets of Examples 1-2, 3-1 and 3-2 of Narasimhan and Jordache — F1, F2, F5 and F6 (case 1); F1 and F2 (case 2); F1 and F6 (case 3) — and reconcile the published measurements (101.91, 64.45, 34.65, 64.20, 36.44 and 98.88, all meters with unit variance) in each case.

Computation.

```
from datareconciliation import classify, reconcile_linear
from datareconciliation.benchmarks import heat_exchanger_bypass

net, data = heat_exchanger_bypass()
A, names = net.incidence(), net.stream_names
cases = {"case 1": ["F1", "F2", "F5", "F6"],
         "case 2": ["F1", "F2"],
         "case 3": ["F1", "F6"]}
for case, meters in cases.items():
    c = classify(A, meters, names)
    m = np.isin(names, meters)
    res = reconcile_linear(A, data["measured"].to_numpy(), np.ones(6),
                           measured=m, names=names)
    print(f"{case}: meters {’ ’.join(meters)}")
    print("   ", c.to_dict())
    print("    estimates:", " ".join(f"{v:.3f}" for v in res.x_hat))

```

Example 03_models/plot_04_bypass:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_04_bypass.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/03_models/plot_04_bypass.ipynb)

What we see. In case 1 the unmeasured F3 and F4 lie on no unmeasured cycle, so both are observable, and every measurement is redundant: merging along F3 and F4 leaves two independent balances in four measured flows. The reconciled values, 100.49, 64.25, 36.24, 64.25, 36.24 and 100.49, are those of the book. In case 2 every flow is observable but nothing is checked: F1 and F2 are nonredundant and are taken at face value, and the other flows follow from them (F3 = F5 = 37.46). In case 3 the two meters check each other through the overall balance F1 = F6 and are reconciled to their mean, 100.395, but the four streams inside form an unmeasured cycle: any flow could circulate through the exchanger and back through the bypass, and none of them is observable (fig. [3.5]).

![Figure 3.5](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/03_models/plot_04_bypass_1.png)

Figure 3.5. The heat exchanger with a bypass of Narasimhan and Jordache with three measurement sets, streams coloured by class: green redundant, orange nonredundant, blue observable, vermilion unobservable. Only case 1 is both observable and redundant.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/03_models/plot_04_bypass.ipynb)[Example `plot_04_bypass.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_04_bypass.html)

Lesson. Observability and redundancy are independent properties: case 2 has the first without the second, case 3 the second without the first. Both are read from the graph before a single number is reconciled.

### 3.7 A larger network



Example 3.4 Classifying the steam network

Task. The second benchmark of the book, a steam and condensate network of nine units and sixteen streams (fig. [3.6]), is the size of the classical studies of gross-error detection. A boiler B supplies the high-pressure header HP; two turbines and a let-down valve feed the medium-pressure header MP; a third turbine feeds the low-pressure header LP; process users draw steam from each header, and condensate returns through the deaerator D. Twelve streams carry flow meters; the turbine flows S4 and S8, the let-down flow S6 and the condensate return S16 do not.

Computation.

```
net, x_true = steam_network()
meters = [
    s for s in net.stream_names if s not in ("S4", "S6", "S8", "S16")
]
c = classify(net.incidence(), meters, net.stream_names)
print(c.counts())
print(
    "unobservable:",
    c.of("unobservable"),
    " nonredundant:",
    c.of("nonredundant"),
)
print(
    "equivalent sets:",
    equivalent_sets(net.incidence(), meters, net.stream_names),
)

```

Example 03_models/plot_03_steam_network:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_03_steam_network.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/03_models/plot_03_steam_network.ipynb)

What we see. All four unmeasured flows are observable, eleven meters are redundant and one, on the let-down outlet S10, is not: with S6 unmeasured, the let-down valve balance S6 = S10 only computes S6 and cannot check S10. Four pairs of meters form equivalent sets. One of them is the textbook case: S5 and S9, the inlet and outlet of turbine T2, are two meters in series on the same flow, and nothing else in the network separates them.

![Figure 3.6](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/03_models/plot_03_steam_network_1.png)

Figure 3.6. The steam network with twelve flow meters (instrument bubbles), coloured by class. Green streams are redundant, the orange let-down outlet S10 is nonredundant, blue unmeasured streams are observable.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/03_models/plot_03_steam_network.ipynb)[Example `plot_03_steam_network.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_03_steam_network.html)

Lesson. Even with three quarters of the streams metered, a network can hide nonredundant meters and indistinguishable pairs; the classification finds them before they mislead the gross-error tests.

In a nutshell: From flowsheet to equations

1.
Units become nodes, streams become edges; an environment node closes the feeds and the products.

2.
The incidence matrix B (+1 in, −1 out, environment row removed) is the coefficient matrix of the total mass balances Bx=0; its m rows are independent, leaving n−m degrees of freedom.

3.
Component and energy balances have the same graph structure but are bilinear (chapter [5](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-470005)).

4.
Partition the columns into measured and unmeasured: Axx+Auu=c.

5.
Classify: unmeasured streams on a cycle of the unmeasured graph are unobservable; measured streams that become self-loops after merging along unmeasured streams are nonredundant. Redundant meters with parallel projected columns form equivalent sets.

Where we go next. Part I has prepared the three ingredients: measurements with an error model, constraints with a structure, and the classification of the variables. Chapter [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004) puts them together in the estimator itself, first for networks whose every stream is measured and then for the realistic case of unmeasured streams.
