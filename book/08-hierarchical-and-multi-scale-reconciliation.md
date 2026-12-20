# 8 Hierarchical and multi-scale reconciliation

> Many systems are measured on several levels at once: a site meter and the meters of its plants and units, hourly readings and a daily fiscal total, a model of the plant and soft sensors of its units.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/08-hierarchical-and-multi-scale-reconciliation.html

## Chapter 8
Hierarchical and multi-scale reconciliation

Many systems are measured on several levels at once: a site meter and the meters of its plants and units, hourly readings and a daily fiscal total, a model of the plant and soft sensors of its units. The levels are tied by aggregation, the simplest linear constraint there is, and they almost never agree. This chapter shows that making them agree is reconciliation with a hierarchical model, applies it to meters across a structure and across time, and then to the predictions of models on several levels, where the same estimator is known in the forecasting literature as optimal forecast reconciliation.

| Question | How are measurements or predictions made coherent across the levels of a hierarchy? |
|---|---|
| Given | Values on every level (some may be missing); their error variances |
| Assumptions | The aggregation is exact: a parent is the sum of its children |
| Result | Coherent values on every level, with their precision |
| In the package | Hierarchy, reconcile_linear, reconcile_hierarchy, error_weights |
|  |

### 8.1 Hierarchies everywhere

Energy is metered at the grid connection, at each plant and at each large consumer; production is reported per line, per plant and per site; national statistics report sectors and their sum; forecasts are made for products, product groups and the total. In each case a hierarchy defines the constraints: every parent equals the sum of its children. Stone, Champernowne and Meade proposed in 1942 to adjust the national income accounts by least squares weighted by the uncertainty of each estimate [[12](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@stone1942)], two decades before the first reconciliation of a refinery [[3](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kuehn1961)]; it is the same problem.

A hierarchy with nb bottom series and n series in total is described by its summing matrixS∈{0,1}n×nb, which expresses every series as a sum of bottom series, or equivalently by one constraint per parent,

| xparent−∑c∈childrenxc=0, | (8.1) |
|---|---|

which collected for all parents gives a constraint matrix A with AS=0. The graph of chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003) reappears: the hierarchy is a flow network in which every parent is a splitter whose outlets are its children.

### 8.2 Reconciling meters across a structure

Figure [8.1] shows the electricity metering of a site: a fiscal meter at the grid connection (0.5 percent uncertainty), two plant meters (1 percent) and sub-meters on four of the five process units (3 percent). Unit U5 has no sub-meter. On a given day the site meter reads 3.5MWh more than the two plant meters together, and plant P1 reads 1.0MWh less than its three sub-meters: the familiar picture of energy reports whose levels do not add up.

![Figure 8.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web17x.svg)

Figure 8.1. The electricity metering of a site: a fiscal meter, two plant meters and sub-meters on four of five units, with their relative uncertainties. Every parent is the sum of its children.



Example 8.1 The electricity metering of a site

Task. Reconcile the readings of the site of fig. [8.1] on one day (simulated), estimate the unmetered unit U5, and compare the relative standard deviations before and after.

Computation.

```
h = Hierarchy(
    {"Site": ["P1", "P2"], "P1": ["U1", "U2", "U3"], "P2": ["U4", "U5"]}
)
A = h.constraint_matrix()
truth = pd.Series(
    {"U1": 42.0, "U2": 18.0, "U3": 25.0, "U4": 61.0, "U5": 14.0}
)
x = h.summing_matrix() @ truth[h.bottom].to_numpy()
rel = {
    "Site": 0.005,
    "P1": 0.01,
    "P2": 0.01,
    "U1": 0.03,
    "U2": 0.03,
    "U3": 0.03,
    "U4": 0.03,
    "U5": np.nan,
}
sigma = np.array([rel[s] * v for s, v in zip(h.series, x)])
measured = np.isfinite(sigma)
y = np.where(measured, x + rng.normal(0, np.nan_to_num(sigma)), np.nan)
res = reconcile_linear(A, y, sigma, measured, names=h.series)
table = res.to_frame()[
    ["measured", "sigma", "reconciled", "sigma_hat", "status"]
]
table.insert(0, "true", x)
print(table.round(2))
m = dict(zip(h.series, y))
print(
    "site - plants: %.2f MWh, P1 - its units: %.2f MWh"
    % (
        m["Site"] - m["P1"] - m["P2"],
        m["P1"] - m["U1"] - m["U2"] - m["U3"],
    )
)

```

Example 08_hierarchical/plot_01_submetering:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/08_hierarchical/plot_01_submetering.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/08_hierarchical/plot_01_submetering.ipynb)

What we see. Reconciliation makes the readings coherent and sharpens them (fig. [8.2]). The plant meters gain most, from 1.0 to 0.7–0.8 percent, because each is checked from above by the site meter and, for P1, from below by the sum of its sub-meters. The structure also shows a limitation that is easy to overlook. Because U5 has no meter, the balance of P2 is used up to compute it, and the sub-meter of U4 becomes nonredundant: it is not corrected at all, and its error passes unchecked into the estimate of U5. In this sample U4 reads 3.7MWh too low, and U5 is estimated at 19.1 instead of 14.0MWh. A missing sub-meter makes its sibling uncheckable, which is the graph rule of section [3.5](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-290003.5) in a new setting.

![Figure 8.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/08_hierarchical/plot_01_submetering_1.png)

Figure 8.2. Relative standard deviations of the site, plant and unit meters (grey) and of the reconciled values (blue). U5 is computed; U4 is nonredundant because its sibling has no meter.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/08_hierarchical/plot_01_submetering.ipynb)[Example `plot_01_submetering.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/08_hierarchical/plot_01_submetering.html)

Lesson. Metering hierarchies are balances, and the graph rules apply: a missing sub-meter makes its sibling nonredundant, and the sibling’s error passes unchecked into the estimate.

### 8.3 Temporal hierarchies

Aggregation also happens in time. An online meter reports hourly quantities; a fiscal meter at a custody transfer point reports the daily total with a much smaller error. The hourly values of a day must add up to the daily total: a temporal hierarchy with 24 children and one parent per day [[55](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@athanasopoulos2017)]. More levels follow naturally: days sum to months, and the monthly invoice is often the most trusted number of all.

![Figure 8.3](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web18x.svg)

Figure 8.3. A temporal hierarchy: the hourly values of a day must add up to the daily total.



Example 8.2 Hourly readings and daily fiscal totals

Task. An online meter reports hourly quantities with a 3 percent random error and reads 1.5t∕h too high on average; a fiscal meter reports precise daily totals. Reconcile every day of simulated data against its fiscal total.

Computation.

```
days, H = 30, 24
hours = np.arange(days * H)
truth = (
    100
    + 20 * np.sin(2 * np.pi * (hours % H) / H)
    + 5 * rng.standard_normal(days * H).cumsum() / 10
)
truth = np.clip(truth, 40, None)  # t per hour
hourly = (
    truth * (1 + 0.03 * rng.standard_normal(truth.size)) + 1.5
)  # 3 % noise and a 1.5 t/h offset
A = np.r_[np.ones(H), -1.0][None, :]  # sum of hours - daily total = 0
rec = np.empty_like(hourly)
for d in range(days):
    sl = slice(d * H, (d + 1) * H)
    total = truth[sl].sum() * (1 + 0.003 * rng.standard_normal())
    y = np.r_[hourly[sl], total]
    sig = np.r_[0.03 * hourly[sl], 0.003 * total]
    rec[sl] = reconcile_linear(A, y, sig).x_hat[:H]
for name, v in [("hourly meter", hourly), ("reconciled", rec)]:
    e = v - truth
    print(
        f"{name:13s}: mean error {e.mean():+.2f} t/h, RMS error "
        f"{np.sqrt(np.mean(e**2)):.2f} t/h"
    )

```

Example 08_hierarchical/plot_02_temporal:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/08_hierarchical/plot_02_temporal.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/08_hierarchical/plot_02_temporal.ipynb)

What we see. Reconciling every day against its fiscal total removes most of the offset, the mean error drops from 1.33 to 0.28t∕h, and the root-mean-square error from 3.35 to 2.97t∕h (fig. [8.4]). The random hourly errors remain: one constraint per day cannot correct 24 independent errors, it can only correct their sum. A temporal hierarchy is therefore most useful against systematic errors of the fine scale, which it removes almost completely, and the reconciled hourly series is consistent with the invoice, which is often the requirement that matters.

![Figure 8.4](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/08_hierarchical/plot_02_temporal_1.png)

Figure 8.4. Three days of hourly readings of an online meter (grey), the same readings reconciled with the daily totals of a fiscal meter (blue), and the true values (dashed).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/08_hierarchical/plot_02_temporal.ipynb)[Example `plot_02_temporal.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/08_hierarchical/plot_02_temporal.html)

Lesson. One constraint per day corrects the sum of 24 errors, not each of them: temporal hierarchies remove systematic errors of the fine scale and make the series consistent with the trusted total.

### 8.4 Reconciling the predictions of models

The values on the levels of a hierarchy need not be measurements. When a quantity is predicted on several levels by independent models — soft sensors on the units, a model of each plant, a forecast for the site — the predictions do not add up, and they can be reconciled exactly like measurements: the prediction errors play the role of the measurement errors, and their variances, estimated on validation data, give the weights. Hanzelik, Kummer and Abonyi developed this approach for the soft sensors of an industrial plant [[56](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@hanzelik2024), [57](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@hanzelik2026thesis)].

The forecasting literature arrived at the same estimator from the other side. For base forecasts y^ of all series and the covariance W of their errors, the reconciled forecasts

| y~=S(STW−1S)−1STW−1y^ | (8.2) |
|---|---|

are the minimum-trace (MinT) or weighted-least-squares reconciliation of Hyndman et al. [[13](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@hyndman2011)] and Wickramasuriya, Athanasopoulos and Hyndman [[58](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@wickramasuriya2019)]; Athanasopoulos et al. review its many variants [[14](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@athanasopoulos2024)]. Equation ([8.2]) is the data-reconciliation estimator ([4.3](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-38002r3)) written in terms of the summing matrix: minimising (y^−y)TW−1(y^−y) subject to Ay=0 gives the same y~, because the columns of S are linearly independent and span the whole null space of A: AS=0 alone would not suffice, every coherent vector must also be a combination of the columns of S. With W=I it is ordinary least squares (OLS) reconciliation; with the diagonal of the validation error covariance it is WLS; with the full, shrunk covariance it is MinT-shrink.



Example 8.3 Reconciling the predictions of models on three levels

Task. Produce simulated base predictions for the eight series of the site hierarchy with errors that differ by level — 2 percent for the site, 3 percent for the plants, 6 to 12 percent for the units — and compare bottom-up summation, OLS and WLS reconciliation on a test period.

Computation.

```
h = Hierarchy(
    {"Site": ["P1", "P2"], "P1": ["U1", "U2", "U3"], "P2": ["U4", "U5"]}
)
S = h.summing_matrix()
T = 600
level = np.array([42.0, 18.0, 25.0, 61.0, 14.0])
bottom = level * (
    1
    + 0.15 * np.sin(np.arange(T)[:, None] / 24 * 2 * np.pi + np.arange(5))
)
truth = bottom @ S.T  # all series, shape (T, 8)
rel_err = pd.Series(
    {
        "Site": 0.02,
        "P1": 0.03,
        "P2": 0.03,
        "U1": 0.08,
        "U2": 0.10,
        "U3": 0.08,
        "U4": 0.06,
        "U5": 0.12,
    }
)[h.series].to_numpy()
base = truth * (1 + rel_err * rng.standard_normal(truth.shape))
val, test = slice(0, 300), slice(300, T)
W = error_weights(base[val] - truth[val], kind="variance")
methods = {
    "base": base[test],
    "bottom-up": base[test][:, [h.series.index(b) for b in h.bottom]]
    @ S.T,
    "OLS": reconcile_hierarchy(h, base[test], np.eye(len(h.series))),
    "WLS": reconcile_hierarchy(h, base[test], W),
}
rmse = pd.DataFrame(
    {
        k: np.sqrt(np.mean((v - truth[test]) ** 2, axis=0))
        for k, v in methods.items()
    },
    index=h.series,
)
print(rmse.round(2))

```

Example 08_hierarchical/plot_03_predictions:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/08_hierarchical/plot_03_predictions.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/08_hierarchical/plot_03_predictions.ipynb)

What we see. Figure [8.5] compares four strategies on a test period. Summing the unit predictions (bottom-up) is coherent by construction, but at the upper levels it is almost twice as bad as the base models, because it throws away the good site and plant models. OLS reconciliation improves the upper levels but makes the two best unit predictions worse, because it weights a 12-percent model like a 2-percent one. WLS reconciliation with weights from the validation errors is the best at every level: it reduces the error of the site prediction by 30 percent and of the worst unit prediction by 47 percent, and it never makes a series worse.

![Figure 8.5](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/08_hierarchical/plot_03_predictions_1.png)

Figure 8.5. Root-mean-square error of four strategies on a test period, relative to the base predictions, for the eight series of the site hierarchy. WLS reconciliation (blue) with weights from validation errors improves every level.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/08_hierarchical/plot_03_predictions.ipynb)[Example `plot_03_predictions.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/08_hierarchical/plot_03_predictions.html)

Lesson. Coherence is easy; the weights are what make it useful — the lesson of chapter [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004) in a new setting.

In a nutshell: Hierarchical reconciliation

1.
Write the hierarchy as constraints, parent − sum of children =0 (or as a summing matrix S); structural and temporal hierarchies can be combined.

2.
Assign uncertainties: meter specifications, or the variances of validation errors for predictions.

3.
Reconcile with ([4.3](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-38002r3)), equivalently ([8.2]); check observability and redundancy, since a missing value at the bottom makes its siblings nonredundant.

4.
Prefer WLS or MinT weights to equal weights; bottom-up and top-down are coherent but waste information.

Where we go next. Part II has so far taken the measurements as given. Chapter [9](https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html#x13-850009) turns the question around and closes the part: which variables should be measured, so that reconciliation can deliver the precision, the redundancy and the fault detection that the plant needs at an acceptable cost.
