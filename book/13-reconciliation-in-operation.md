# 13 Reconciliation in operation

> A reconciliation study answers a question once; a reconciliation service answers it every hour for years, while meters age, the plant changes and the models built on its results are used for decisions.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html

## Chapter 13
Reconciliation in operation

A reconciliation study answers a question once; a reconciliation service answers it every hour for years, while meters age, the plant changes and the models built on its results are used for decisions. This chapter describes what it takes to run reconciliation as a service: the cycle in which it runs, the monitoring that turns its residuals into early warnings of slow faults, the rules that decide between fixing an instrument and retraining a model, and the documentation that keeps the whole chain reproducible.

| Question | How does reconciliation stay trustworthy, and keep models trustworthy, over months of operation? |
|---|---|
| Given | A reconciliation model; a stream of measurements; laboratory results; models that use the reconciled data |
| Assumptions | Faults develop slowly or appear suddenly; the plant changes from time to time |
| Result | Alarms for drifting meters and changing models; maintenance decisions; versioned, documented models |
| In the package | BalanceMonitor, cusum, ewma, RetrainPolicy, ModelCard, ModelRegistry |
|  |

### 13.1 From a study to a service

Figure [13.1] shows the cycle of an online reconciliation service. Raw signals are checked for validity (range, frozen values, spikes) before anything else, because a frozen transmitter is a gross error that no balance needs to find. Steady windows are selected and averaged, or a dynamic estimator runs on every sample. The reconciliation produces reconciled values, estimates of unmeasured variables and parameters, and the statistics of chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006). These are stored with the raw data and with the version of the model that produced them, and passed on to the users: accounting, optimisation, the models of chapter [11](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10400011), the operators. The monitoring layer watches the statistics over time, and its decisions — check an instrument, revise the model, retrain a data-driven model — close the loop.

![Figure 13.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web24x.svg)

Figure 13.1. The cycle of an online reconciliation service: validate, reconcile, store with the model version, monitor over time, and act on the instruments, the model or the models that use the data.

The cycle is the reconciliation counterpart of the lifecycle that the machine-learning community describes as MLOps or CRISP-ML(Q): versioned data and models, automated validation, monitoring and controlled updates [[79](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@studer2021), [80](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kreuzberger2023)]. Reconciliation brings something the generic lifecycle lacks, a physical reference: whether the data obey the balances can be tested on every sample, without waiting for labels.

### 13.2 Monitoring slow faults

The tests of chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) judge one sample at a time. They catch a meter that jumps; they miss a meter that drifts, because at every instant the drift is small compared with the noise. Over many samples the standardised adjustment of the drifting meter acquires a mean that moves away from zero, and the classical charts of statistical process control detect such a shift: the exponentially weighted moving average (EWMA) and the cumulative sum (CUSUM) [[81](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@macgregor1995)]. Applied to the measurement-test statistics of a reconciliation service, they turn the residuals into an early warning of calibration drift.



Example 13.1 A slowly drifting meter

Task. Reconcile the teaching plant every hour for thirty simulated days; from day 10 the reactor-feed meter F2 drifts upwards by 0.3kg∕h per day. Compare the per-sample measurement test with a CUSUM chart of the same statistic.

Computation.

```
net, x = teaching_plant()
meters = ["F1", "F2", "F3", "F4", "F6"]
sig = {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6}
hours = np.arange(30 * 24)
drift = np.clip(hours / 24 - 10, 0, None) * 0.3  # kg/h, from day 10
z, flagged = , 
for h, d in zip(hours, drift):
    y = {
        s: x[s] + rng.normal(0, sig[s]) + (d if s == "F2" else 0.0)
        for s in meters
    }
    mt = measurement_test(reconcile(net, y, sig))
    mt.index = meters
    z.append(mt.loc["F2", "z"])
    flagged.append(bool(mt.loc["F2", "suspect"]))
z = np.array(z)
chart = cusum(z, mu0=0.0, sigma=1.0, k=0.5, h=5.0)
first = hours[chart["alarm"].to_numpy()][0] / 24
print(
    "per-sample test flags F2 in %.1f %% of the hours after day 10"
    % (100 * np.mean(np.array(flagged)[hours >= 240]))
)
print(
    "CUSUM alarm on day %.1f, when the drift was %.2f kg/h (%.2f sigma of "
    "the meter)"
    % (first, (first - 10) * 0.3, (first - 10) * 0.3 / 2.5)
)

```

Example 13_operation/plot_01_drift:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/13_operation/plot_01_drift.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/13_operation/plot_01_drift.ipynb)

![Figure 13.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/13_operation/plot_01_drift_1.png)

Figure 13.2. Hourly reconciliation of the teaching plant for 30 days; from day 10 (dotted) the reactor-feed meter drifts. Top: the measurement-test statistic of the meter, sample by sample. Bottom: its CUSUM chart, which crosses the limit five days into the drift.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/13_operation/plot_01_drift.ipynb)[Example `plot_01_drift.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/13_operation/plot_01_drift.html)

What we see. After the onset the per-sample measurement test flags the meter in only 10 percent of the hours, too rarely and too irregularly to act on. A CUSUM chart of the same statistic, with a reference value of half a standard deviation and a limit of five, raises an alarm on day 15.3, when the drift has reached 1.6kg∕h, two thirds of the meter’s standard deviation (fig. [13.2]). The meter can be recalibrated long before its error matters for the balances, and the equivalent sets of section [3.6](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-300003.6) tell in advance which drifts such a chart can attribute to a single meter.

Lesson. Slow faults need memory: a CUSUM of the measurement test accumulates evidence that a single sample cannot provide.

### 13.3 Instruments first: deciding what to fix

Models built on reconciled data need maintenance decisions, and the most common error is to retrain a model when its inputs are at fault. A model retrained on data from a failed meter learns the failure. Reconciliation separates the two cases, because an instrument fault violates the balances and a process change does not. A simple policy uses two indicators: the share of recent samples that fail the global test, and the bias of the model against the laboratory relative to its validation error. Balance violations call for an instrument check and postpone any retraining, since inputs that violate the balances are not trustworthy training data; a laboratory bias with clean balances calls for retraining.



Example 13.2 A maintenance policy in operation

Task. Run the purity model of example [11.2](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-107001r2) for sixty simulated days. On day 20 the recycle meter starts to read 8kg∕h too high and is repaired on day 30; on day 40 the catalyst is replaced, which lowers the purity by 0.6 percentage points at the same recycle ratio. Evaluate the policy once a day.

Computation.

```
net, _ = teaching_plant()
B = net.incidence()
sigma = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])


def hour(ratio, day):
    feed = 100 + 6 * rng.standard_normal()
    recycle, purge = ratio * feed, 0.08 * feed
    x = np.array(
        [
            feed,
            feed + recycle,
            feed + recycle,
            feed - purge,
            recycle + purge,
            recycle,
            purge,
        ]
    )
    y = x + rng.normal(0, sigma)
    if day >= 20 and day < 30:
        y[5] += 8.0  # recycle meter fault, repaired on day 30
    purity = (
        99.5
        - 6.0 * np.exp(-3.0 * (ratio - 0.5))
        - (0.6 if day >= 40 else 0.0)
    )
    return y, purity


train = [hour(rng.uniform(0.5, 1.1), 0) for _ in range(400)]
Ytr = np.array([t[0] for t in train])
lab_tr = np.array([t[1] for t in train]) + rng.normal(0, 0.1, 400)
ratio = FunctionTransformer(lambda Y: (Y[:, 5] / Y[:, 0])[:, None])
model = make_pipeline(
    ReconcilingTransformer(B, sigma),
    ratio,
    PolynomialFeatures(3),
    Ridge(1e-6),
).fit(Ytr, lab_tr)
val = [hour(rng.uniform(0.6, 1.0), 0) for _ in range(200)]
rmse_val = float(
    np.sqrt(
        np.mean(
            (
                model.predict(np.array([v[0] for v in val]))
                - np.array([v[1] for v in val])
            )
            ** 2
        )
    )
)
print("validation RMSE %.3f %%" % rmse_val)
policy = RetrainPolicy(
    max_violation_rate=0.2, max_lab_bias=2.5, min_lab_samples=8
)
log, viol, lab_err = , , 
for day in range(60):
    r = rng.uniform(0.6, 1.0)
    samples = [
        hour(r + 0.02 * rng.standard_normal(), day) for _ in range(24)
    ]
    viol += [
        global_test(reconcile_linear(B, y, sigma))["gross_error"]
        for y, _ in samples
    ]
    y, purity = samples[12]
    lab_err.append(purity + rng.normal(0, 0.1) - model.predict(y[None])[0])
    d = policy.evaluate(
        np.mean(viol[-48:]), np.array(lab_err[-8:]), rmse_val
    )
    log.append(
        {
            "day": day,
            "violations": np.mean(viol[-48:]),
            "lab_bias": np.mean(lab_err[-8:]),
            "action": d.action,
        }
    )
log = pd.DataFrame(log)
print(log.groupby("action")["day"].agg(["min", "max", "count"]))

```

Example 13_operation/plot_02_policy:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/13_operation/plot_02_policy.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/13_operation/plot_02_policy.ipynb)

![Figure 13.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/13_operation/plot_02_policy_1.png)

Figure 13.3. Sixty days of the inferential purity model of section [11.3](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10700011.3)in operation. Top: share of hourly samples of the last two days failing the global balance test. Bottom: mean laboratory error of the last eight days in units of the validation error. Shaded: days with an instrument check (orange) and with retraining (green).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/13_operation/plot_02_policy.ipynb)[Example `plot_02_policy.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/13_operation/plot_02_policy.html)

What we see. The policy, evaluated once a day, asks for an instrument check from day 20 to day 30: the balance violations jump from a few percent to 80–95 percent. During the fault the model’s predictions also drift away from the laboratory, because they are computed from the faulty recycle meter, but the policy does not retrain: the inputs, not the model, are wrong. After the catalyst change the balances stay clean and the laboratory bias grows; the policy asks for retraining from day 44, four days after the change, when eight daily laboratory results have accumulated enough evidence (fig. [13.3]). There are no false actions in the forty days without a fault.

Lesson. Balances tell an instrument fault from a process change: fix the instrument when the balances fail, retrain the model when they hold and the laboratory disagrees.

The thresholds of such a policy are tuning parameters that trade the delay of a decision against false actions, exactly like the level of a statistical test. Their values should be chosen on historical data with known events, and revised as the plant and its instruments age.

### 13.4 Keeping the chain reproducible

A reconciled value is the output of a model — a graph, a set of balances and correlations, an error covariance, solver settings — applied to raw data. When any of these change, the reconciled history changes too, and decisions made on it can no longer be explained. Four practices keep the chain reproducible.

- Version the reconciliation model. The incidence matrix, the constraints, Σ and the bounds are configuration, kept under version control and identified in every stored result.
- Store raw data with the results. Reconciliation is cheap to repeat; raw data cannot be recovered.
- Document every model. A model card states the purpose, the data, the validation results, the known limitations and the owner of a model [[79](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@studer2021)]; the package’s ModelCard and ModelRegistry keep cards and versions of reconciliation and data-driven models together, with a fingerprint of the training data.
- Record the decisions. Instrument checks, model revisions and retraining are events in the history of the data; recorded with their reasons, they explain the discontinuities that every long data set has.

In a nutshell: Reconciliation in operation

1.
Run the cycle: validate signals, reconcile steady windows (or MHE), store results with the model version, monitor, act.

2.
Monitor the statistics over time: CUSUM or EWMA charts of the standardised adjustments reveal drifts that single-sample tests miss.

3.
Decide with reconciliation: balance violations call for the instruments first; retrain data-driven models only when the balances are clean and the laboratory disagrees.

4.
Version the reconciliation model, keep the raw data, document models with cards, record every decision.

Where we go next. Part IV turns to the most common consumer of reconciled data in a plant: the soft sensor, which predicts a quality that is measured rarely or late. Chapter [14](https://complexsystemsintelligence.github.io/datareconciliation/book/14-data-driven-soft-sensors.html#x18-12400014) builds data-driven soft sensors on classical benchmarks and sets the standards against which the later chapters are judged.
