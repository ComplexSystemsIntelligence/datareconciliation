# 17 Monitoring, diagnosis and the applicability domain

> A soft sensor in operation needs a second model beside it: one that tells whether the plant still looks like the data the soft sensor was built on. Statistical process monitoring provides it.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html

## Chapter 17
Monitoring, diagnosis and the applicability domain

A soft sensor in operation needs a second model beside it: one that tells whether the plant still looks like the data the soft sensor was built on. Statistical process monitoring provides it. This chapter introduces the two statistics of multivariate monitoring, Hotelling’s T2 and the squared prediction error Q, tests them on the Tennessee Eastman benchmark, and shows how contributions lead from an alarm to a cause. It then turns the same statistics into the applicability domain of a soft sensor: the region of inputs in which its predictions are supported by data. Balance residuals, the monitoring statistics that come from reconciliation, complete the picture.

| Question | How do we know, sample by sample, whether the plant and the inputs of a soft sensor are in the state the models were built for? |
|---|---|
| Given | Data of normal operation; the inputs of a soft sensor in operation |
| Assumptions | Normal operation is described by the correlation structure of the training data |
| Result | Alarms with controlled false-alarm rates; the variables responsible for an alarm; a validity flag for each prediction |
| In the package | PCAMonitor, ApplicabilityDomain, BalanceMonitor, load_tep |
|  |

### 17.1 Two statistics

Process variables are correlated: flows, temperatures and pressures of a plant move together because the plant links them. Principal component analysis (PCA) of standardised normal-operation data finds the few directions in which they move, and two statistics measure how a new sample departs from this picture [[81](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@macgregor1995), [98](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@qin2003)]. With the loadings P of the first k components and their variances λa, a standardised sample z has the scores t=PTz and the residual e=z−Pt, and

| T2=∑a=1kta2λa,Q=eTe. | (17.1) |
|---|---|

T2 is large when the sample moves along the usual directions but further than usual; Q is large when it breaks the correlation structure, moving in a direction the training data never moved (fig. [17.1]). Control limits follow from an F distribution for T2 and from the approximation of Jackson and Mudholkar for Q [[99](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@jackson1979)].

![Figure 17.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web30x.svg)

Figure 17.1. Normal-operation data (grey) and their PCA model. A sample far along the model plane has a largeT2; a sample off the plane, breaking the correlation structure, has a largeQ.

Reconciliation has its own monitoring statistics: the global test statistic and the standardised adjustments of every sample (chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006)), followed over time with CUSUM or EWMA charts (section [13.2](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-12100013.2)). They differ from T2 and Q in one important respect: their reference is a model of physics, not a sample of history. A balance holds in every operating regime, including those never seen before; a PCA model of history knows only the regimes in its training data. The two kinds of statistic therefore complement each other: balance statistics are specific to instruments and immune to new regimes, PCA statistics see every kind of change, including those no balance describes.

### 17.2 The Tennessee Eastman benchmark

The Tennessee Eastman process is a simulated chemical plant with five units — reactor, condenser, recycle compressor, separator and stripper — and four reactions, published by Downs and Vogel as a plant-wide control problem [[16](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@downs1993)]. The data set of Braatz and co-workers, simulated with the plant under closed-loop control, became the standard benchmark of process monitoring [[100](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@russell2000), [101](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@chiang2001book)]: 41 measurements and 11 manipulated variables sampled every three minutes, 500 samples of normal operation for training, and for each of 21 faults a test record of 960 samples with the fault introduced after sample 160. The package downloads the records on first use with load_tep.



Example 17.1 Fault detection on the Tennessee Eastman process

Task. Fit a PCA model with nine components to the normal training record of the Tennessee Eastman process, set the limits of T2 and Q at a nominal level of 1 percent, and compute the false-alarm rates on the normal test record and the detection rates and delays for the 21 faults.

Computation.

```
normal = load_tep(0)  # 500 x 52
monitor = PCAMonitor(n_components=9, alpha=0.01).fit(normal.to_numpy())
s0 = monitor.statistics(load_tep(0, "test").to_numpy())
a0 = s0.alarm.to_numpy()
episodes = int(np.sum(a0[1:] & ~a0[:-1]) + a0[0])
print(
    f"normal test record: false alarms T2 {np.mean(s0.T2 > s0.T2_limit):.1%}, "
    f"Q {np.mean(s0.Q > s0.Q_limit):.1%}, either {a0.mean():.1%} in "
    f"{episodes} episodes"
)


def detection_delay(alarm, onset=160, run=3):
    """Minutes from the onset to the first of ‘‘run‘‘ consecutive alarms (3-min samples)."""
    for k in range(onset, len(alarm) - run + 1):
        if alarm[k : k + run].all():
            return 3 * (k - onset)
    return np.nan


rows = {}
for f in range(1, 22):
    s = monitor.statistics(load_tep(f, "test").to_numpy())
    after = np.arange(len(s)) >= 160
    t2, q, alarm = (
        (s.T2 > s.T2_limit).to_numpy(),
        (s.Q > s.Q_limit).to_numpy(),
        s.alarm.to_numpy(),
    )
    rows[f] = {
        "T2": t2[after].mean(),
        "Q": q[after].mean(),
        "either": alarm[after].mean(),
        "false alarms": alarm[~after].mean(),
        "delay (min)": detection_delay(alarm),
    }
detection = pd.DataFrame(rows).T
print(detection.round(2))

```

Example 17_monitoring/plot_01_tep:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_01_tep.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/17_monitoring/plot_01_tep.ipynb)

What we see. A PCA model with nine components, fitted to the normal data, has false-alarm rates of 2.1 percent for T2 and 5.2 percent for Q on the normal test record, at a nominal level of 1 percent; with an alarm raised by either statistic the rate is 7.2 percent, in 44 separate alarm episodes over 48 hours. Operators judge a monitor by such episodes, and in practice an alarm is raised only after a few consecutive violations. The excess is typical: the records are autocorrelated and the training record is short, while the limits assume independent samples and a well-estimated covariance. Figure [17.2] shows the detection rates. Eleven faults are detected in more than 90 percent of the faulty samples, mostly by Q, and for six of them three consecutive alarms follow within six minutes of the onset; faults 3, 9 and 15 are almost invisible (11, 10 and 16 percent, close to the false-alarm rate). This pattern is reported consistently in the literature [[100](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@russell2000), [101](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@chiang2001book)]: the three faults change the measured variables so little that the control system absorbs them, and many studies leave them out of comparisons for that reason.

![Figure 17.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/17_monitoring/plot_01_tep_1.png)

Figure 17.2. Detection rates ofT2andQfor the 21 faults of the Tennessee Eastman process (PCA with nine components, 99 percent limits). Faults 3, 9 and 15 remain at the level of false alarms.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/17_monitoring/plot_01_tep.ipynb)[Example `plot_01_tep.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_01_tep.html)

Lesson. Monitoring statistics see every change of the correlation structure, but their limits rest on assumptions — independence, a long training record — that plant data rarely meet; judge a monitor by its alarm episodes, not by nominal rates.

### 17.3 From an alarm to a cause

An alarm says that something changed; it does not say what. The contribution of variable j to Q is its squared residual ej2; its contribution to T2 is the part of the statistic that passes through it. Variables with large contributions are where to look, with the caveat that a fault spreads through the controllers to variables it did not originally affect [[98](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@qin2003), [102](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@yue2001)].



Example 17.2 Diagnosing a cooling-water fault

Task. Compute the contributions of the variables to Q and T2 for fault 4 of the Tennessee Eastman process, a step in the inlet temperature of the reactor cooling water.

Computation.

```
normal = load_tep(0)
monitor = PCAMonitor(n_components=9, alpha=0.01).fit(normal.to_numpy())
fault = load_tep(4, "test")
s = monitor.statistics(fault.to_numpy())
cq = monitor.q_contributions(fault.to_numpy())[160:].mean(0)
ct = monitor.t2_contributions(fault.to_numpy())[160:].mean(0)
top = np.argsort(cq)[::-1][:3]
print(
    "largest Q contributions:",
    ", ".join(f"{fault.columns[i]} ({cq[i] / cq.sum():.0%})" for i in top),
)
print("largest T2 contribution:", fault.columns[np.argmax(np.abs(ct))])

```

Example 17_monitoring/plot_02_diagnosis:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_02_diagnosis.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/17_monitoring/plot_02_diagnosis.ipynb)

What we see. The temperature controller of the reactor opens the cooling-water valve to compensate, so that the reactor temperature itself returns to its set point. T2 hardly moves (10 percent of the faulty samples flagged), Q flags all of them, and its contributions point at the manipulated cooling-water flow XMV(10), with 45 percent of Q, followed by the reactor temperature XMEAS(9) and the cooling-water outlet temperature XMEAS(21), with 4 and 3 percent (fig. [17.3]). The diagnosis is correct and instructive: the symptom appears in the controller’s action, not in the controlled variable. A soft sensor that used the reactor temperature as an input would see nothing unusual.

![Figure 17.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/17_monitoring/plot_02_diagnosis_1.png)

Figure 17.3. Fault 4 of the Tennessee Eastman process:T2andQwith their limits (the fault starts at the dotted line) and the mean contributions of the 52 variables toQin the faulty period.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/17_monitoring/plot_02_diagnosis.ipynb)[Example `plot_02_diagnosis.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_02_diagnosis.html)

Lesson. Under closed-loop control the symptom of a fault appears in the controller’s action, not in the controlled variable; contributions must be read with the control structure in mind.

### 17.4 The applicability domain of a soft sensor

A data-driven model interpolates between its training samples; outside the region they cover its prediction is an extrapolation of unknown quality, even when the number looks plausible. Section [14.5](https://complexsystemsintelligence.github.io/datareconciliation/book/14-data-driven-soft-sensors.html#x18-12900014.5) showed the consequence for tree ensembles. A PCA model of the training inputs of a soft sensor describes that region, and the statistics ([17.1]) of a new input measure how far it lies outside: T2 for an input that is unusually far along the directions of normal variation, Q for one that breaks their correlation. Yue and Qin’s combined index φ=T2∕Tlim ⁡2+Q∕Qlim ⁡ summarises the two in one number [[102](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@yue2001)]. A prediction whose input is outside both limits is flagged; the prediction itself is still computed, but it is not used for control or reporting without a warning.



Example 17.3 The applicability domain of an H2S soft sensor

Task. Train a ridge regression and gradient-boosted trees for the H2S concentration in the tail gas of the sulphur recovery unit of Fortuna and co-workers [[15](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@fortuna2007), [103](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@fortuna2003)] on the first 4000 minutes of the record, run them for the remaining six days, and flag the predictions whose inputs lie outside a three-component PCA model of the training inputs.

Computation.

```
X, Y = load_sru()
L = lagged(X, [0, 2, 5, 10])
y = Y.loc[L.index, "H2S"].to_numpy()
Z = L.to_numpy()
train, test = np.arange(0, 4000), np.arange(4100, len(y))
domain = ApplicabilityDomain(n_components=3, alpha=0.01).fit(Z[train])
inside = domain.inside(Z[test])
models = {
    "ridge": make_pipeline(
        StandardScaler(), RidgeCV(np.logspace(-3, 3, 13))
    ),
    "boosted trees": HistGradientBoostingRegressor(random_state=0),
}
err = {}
for name, m in models.items():
    e = m.fit(Z[train], y[train]).predict(Z[test]) - y[test]
    err[name] = e
    print(
        f"{name:13s}: RMSE {np.sqrt(np.mean(e**2)):.4f} overall, "
        f"{np.sqrt(np.mean(e[inside] ** 2)):.4f} inside, "
        f"{np.sqrt(np.mean(e[~inside] ** 2)):.4f} outside the domain"
    )
print(
    f"{np.mean(~inside):.0%} of the test samples lie outside the "
    f"applicability domain"
)

```

Example 17_monitoring/plot_03_domain:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_03_domain.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/17_monitoring/plot_03_domain.ipynb)

What we see. A PCA model of the training inputs with three components finds 34 percent of the test samples outside the domain. That third carries most of the error (fig. [17.4]): the ridge regression has an error of 0.0285 inside and 0.0437 outside, the boosted trees 0.0365 inside and 0.144 outside, four times as much. The domain does not repair the predictions; it says which ones not to believe, which is what an operator needs to know.

![Figure 17.4](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/17_monitoring/plot_03_domain_1.png)

Figure 17.4. Absolute errors of two H2S soft sensors of the sulphur recovery unit (top) and the combined indexφof their inputs (bottom); shading marks samples outside the applicability domain.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/17_monitoring/plot_03_domain.ipynb)[Example `plot_03_domain.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_03_domain.html)

Lesson. The applicability domain does not repair a prediction; it says which predictions not to believe, which is what an operator needs to know.

Validity in operation: three questions per prediction

1.
Are the inputs consistent with each other and with the balances? (global test, chapter [15](https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html#x19-13100015))

2.
Are the inputs inside the region the model was trained on? (T2, Q or φ of the inputs)

3.
Is the model still right where it is used? (laboratory residuals, interval coverage, chapter [18](https://complexsystemsintelligence.github.io/datareconciliation/book/18-adaptive-soft-sensors-and-their.html#x22-14600018))

A prediction that fails the first question points to an instrument; one that fails only the second points to a new operating regime; one that fails only the third points to a change of the process itself.

In a nutshell: Monitoring and the applicability domain

1.
Monitor the plant with T2 (variation along the usual directions) and Q (new directions); set limits from normal data and check the false-alarm rate on separate normal data.

2.
Follow alarms to causes with contributions, remembering that controllers move faults from controlled to manipulated variables.

3.
Give every soft sensor an applicability domain: a PCA model of its training inputs. Flag predictions from inputs outside it.

4.
Combine PCA statistics, which see every change but know only the past, with balance statistics, which are specific to instruments and valid in every regime.

Where we go next. Monitoring tells when a soft sensor no longer fits the plant; chapter [18](https://complexsystemsintelligence.github.io/datareconciliation/book/18-adaptive-soft-sensors-and-their.html#x22-14600018) decides what to do then: update the model continuously, or retrain it by rule, test the new version in shadow and promote it on evidence.
