# 19 Deployment and a complete case

> A soft sensor is useful only when its predictions reach the people and the controllers that act on them, reliably, every minute, for years.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/19-deployment-and-a-complete-case.html

## Chapter 19
Deployment and a complete case

A soft sensor is useful only when its predictions reach the people and the controllers that act on them, reliably, every minute, for years. This last chapter connects the models of the book to the plant’s information systems: where a soft sensor runs, how it reads its inputs and writes its outputs, and what it must record so that every prediction can be explained later. It then puts everything together on the teaching plant, from the flowsheet to a soft sensor that runs for a month through a meter fault, a catalyst change and a move into a new operating region, and decides each time what to do.

| Question | How does a validated soft sensor become a dependable part of plant operation? |
|---|---|
| Given | A validated model with its reconciliation, intervals and applicability domain; the plant’s historian and control system |
| Assumptions | The plant provides a historian or an OPC UA server, laboratory results in a LIMS, and a place to run the model |
| Result | A running soft sensor that writes predictions, intervals and validity flags as tags, and a record of every decision |
| In the package | Historian, SoftSensorRuntime, SoftSensorService, ShadowDeployment, opcua_write |
|  |

### 19.1 Where a soft sensor lives

Figure [19.1] shows the usual architecture. Field instruments report to the distributed control system (DCS), which stores the signals in a process historian; laboratory results are kept in a laboratory information management system (LIMS) and copied to the historian with the time stamps of sampling. The soft sensor runs as a service next to the historian, on a server or an edge device close to the process: it reads the latest values of its input tags, reconciles them, predicts, and writes the prediction, its interval and its validity flag back as tags. From there they reach the operator displays and, if the soft sensor is part of a control loop, the controller. OPC UA (IEC 62541) is the common interface for reading and writing tags across vendors. Hanzelik, Kummer and Abonyi described such a framework for soft sensors on edge devices, with model training in the cloud and inference at the edge [[109](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@hanzelik2022)].

![Figure 19.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web33x.svg)

Figure 19.1. A soft sensor in the plant’s information systems. The service reads its inputs from the historian, writes its outputs back as tags, publishes them to operators and controllers, and records every model version and decision.

Three requirements follow from the architecture. The service must be robust to its inputs: a frozen tag, a missing value or a communication failure must produce an invalid flag, not a plausible number (the signal checks of section [13.1](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-12000013.1)). It must be traceable: every stored prediction carries the version of the model and of the reconciliation that made it (section [13.4](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-12300013.4)). And it must be secure: a soft sensor that writes to the control system is part of it, with the access control and network separation that standards such as IEC 62443 require; writes to control loops are better done through the DCS, which keeps the final authority, than directly.

### 19.2 Reading, predicting, writing

The package does not replace a historian, a DCS or an MLOps platform. It provides the few pieces that connect a validated model to them, in a form that can be tested offline: Historian, a minimal in-memory stand-in for a process historian that replays recorded data as if they were arriving online, and SoftSensorRuntime, which polls new input values, passes them through a SoftSensorService (section [13.3](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-12200013.3)) and writes name, name.lo, name.hi and name.valid back as tags. Laboratory results arrive hours after their samples were taken; when one appears in the historian for a sample already processed, the runtime attaches it to the original prediction and its model version, once, and records when it arrived, so that the comparison is made with the prediction that was actually used. Against a real server only the reading and writing change; with OPC UA they are a few lines:

```
from datareconciliation.softsensors import opcua_write
status = opcua_write("opc.tcp://historian:4840",
                     {"ns=2;s=QI101.PV": prediction,   # Double
                      "ns=2;s=QI101.HI": upper,        # Double
                      "ns=2;s=QI101.LO": lower,        # Double
                      "ns=2;s=QI101.VALID": valid})    # Boolean
```

The OPC UA type follows the Python type and must match the data type of each node; every node is written separately and the returned status shows a partly failed write. These details, and the handling of a failed write, are to be checked on a test server before the first write to a live one. Authentication, certificates and the write permissions of the nodes are configured on the server; in production they are not optional.

### 19.3 A complete case

The case collects the methods of the book on the teaching plant (fig. [19.2]). The purity of the product is measured in the laboratory three times a day; a soft sensor predicts it every hour from the seven flow meters. The flowsheet gives the balances (chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003)); reconciliation cleans the inputs in training and in operation (chapters [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004) and [15](https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html#x19-13100015)); a model of the purity is trained on reconciled data and wrapped in conformal intervals (chapters [11](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10400011) and [15](https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html#x19-13100015)); a PCA model of the reconciled training inputs is its applicability domain (chapter [17](https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html#x21-14100017)); a daily review applies the maintenance policy (chapters [13](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-11900013) and [18](https://complexsystemsintelligence.github.io/datareconciliation/book/18-adaptive-soft-sensors-and-their.html#x22-14600018)).

![Figure 19.2](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web34x.svg)

Figure 19.2. From the flowsheet to a soft sensor in operation: the chain of the complete case and the chapters behind each link.



Example 19.1 A month of a soft sensor in operation

Task. Build the soft-sensor service of fig. [19.2] on simulated training data of the teaching plant, then replay thirty days of a recorded historian with three built-in events: on days 8 to 12 the recycle meter reads 8kg∕h too high; on day 18 a new catalyst lowers the purity by 0.6 percentage points at the same recycle ratio; from day 24 the plant runs at recycle ratios around 1.4, above the training range of 0.5 to 1.1.

Computation.

```
n = 800  # historical data for development
feed, ratio = 100 + 6 * rng.standard_normal(n), rng.uniform(0.5, 1.1, n)
hist = pd.DataFrame(
    flows(feed, ratio) + rng.normal(0, sigma, (n, 7)), columns=tags
)
lab_hist = purity(ratio) + rng.normal(0, 0.1, n)
reconciler = ReconcilingTransformer(A, sigma).fit(hist)
Xr = reconciler.transform(hist.to_numpy())
model = ConformalRegressor(
    make_pipeline(
        FunctionTransformer(lambda X: (X[:, 5] / X[:, 0])[:, None]),
        PolynomialFeatures(3),
        Ridge(1e-6),
    ),
    alpha=0.1,
).fit(Xr, lab_hist)
domain = ApplicabilityDomain(n_components=2, alpha=0.01).fit(Xr)
feed_v, ratio_v = (
    100 + 6 * rng.standard_normal(300),
    rng.uniform(0.5, 1.1, 300),
)  # a separate validation set
Yv = flows(feed_v, ratio_v) + rng.normal(0, sigma, (300, 7))
rmse_val = float(
    np.sqrt(
        np.mean(
            (
                model.predict(reconciler.transform(Yv))
                - purity(ratio_v)
                - rng.normal(0, 0.1, 300)
            )
            ** 2
        )
    )
)
service = SoftSensorService(
    model,
    hist,
    rmse_val,
    policy=RetrainPolicy(max_lab_bias=2.0, min_lab_samples=5),
    reconciler=reconciler,
    balance_check=lambda y: global_test(reconcile_linear(A, y, sigma))[
        "gross_error"
    ],
)

```

Example 19_deployment/plot_01_runtime:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/19_deployment/plot_01_runtime.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/19_deployment/plot_01_runtime.ipynb)

The validation error that sets the scale of the laboratory bias is measured on a separate validation sample, not derived from the conformal interval, which would assume normally distributed errors. Every decision of the review carries stable codes (LAB_BIAS, BALANCE_VIOLATIONS, OUT_OF_RANGE, …) besides its reasons in words; programs act on the codes, people read the words.

Every day the runtime processes the new hours, and the review decides on the last two days. A decision to retrain on the evidence of a laboratory bias is answered by a recalibrated version, whose offset is re-estimated from the laboratory values of the last two days; a decision caused by inputs outside the training range is reported but not acted on, because no recalibration repairs an extrapolation.

Computation.

```
historian = Historian.from_frame(record.assign(QI_lab=lab))
runtime = SoftSensorRuntime(
    service,
    historian,
    tags,
    lab_tag="QI_lab",
    name="QI101",
    validity=lambda x: domain.inside(reconciler.transform(x)),
)


decisions, last_action = , 0
for day in range(1, 31):
    historian.advance(day * 24 - 1)  # a day of data has arrived
    runtime.poll()
    hours_since = day * 24 - last_action
    if hours_since < 24:
        continue  # judge a new version on its own data
    d = service.review(window=min(48, hours_since))
    if d.action == "none":
        continue
    decisions.append((day, d.action, "; ".join(d.reasons)))
    if (
        d.action == "retrain" and "LAB_BIAS" in d.codes
    ):  # a stable code, not the wording
        f = service.frame().iloc[-48:]
        service.model = Recalibrated(
            service.model, float((f["lab"] - f["prediction"]).mean())
        )
        decisions[-1] = (day, "recalibrate", decisions[-1][2])
    last_action = day * 24
out = historian.read(
    ["QI101", "QI101.lo", "QI101.hi", "QI101.valid"], start=-1
)
for day, action, why in decisions:
    print(f"day {day:2d}: {action:17s} {why}")

```

Example 19_deployment/plot_01_runtime:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/19_deployment/plot_01_runtime.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/19_deployment/plot_01_runtime.ipynb)

![Figure 19.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/19_deployment/plot_01_runtime_1.png)

Figure 19.3. Thirty days of the purity soft sensor in operation. Top: true purity, laboratory values, prediction with its 90 percent interval, and predictions flagged as outside the applicability domain. Bottom: share of hourly samples failing the global balance test. Dotted lines: decisions of the daily review (red: check instruments; green: recalibrate; orange: inputs outside the training range).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/19_deployment/plot_01_runtime.ipynb)[Example `plot_01_runtime.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/19_deployment/plot_01_runtime.html)

What we see. The decisions follow the events (fig. [19.3]). From day 9 to day 12 the review reports balance violations in 54 to 96 percent of the hours and asks for the instruments to be checked; it postpones retraining even though the interval coverage falls, because the inputs cannot be trusted. Reconciliation keeps the prediction close to the truth meanwhile. After the catalyst change the laboratory disagrees with the prediction while the balances are clean. On day 19 the interval coverage has already fallen and the review asks for retraining, without a measured bias yet; on day 21, when enough laboratory values have accumulated, the review finds a bias of 4.4 validation errors and the recalibrated version brings the prediction back. From day 25 most inputs lie outside the training range: the predictions are flagged, the review asks for a new model, and the prediction indeed drifts away from the truth, by up to half a percentage point, because the model extrapolates. Nothing in the review needed a human to look at a plot; every decision was made from the three signals of table [18.1](https://complexsystemsintelligence.github.io/datareconciliation/book/18-adaptive-soft-sensors-and-their.html#x22-147003r1) and written to the decision log with its reasons.

Lesson. Three signals — balances, applicability domain, laboratory — are enough to tell an instrument fault, a process change and an extrapolation apart, and to act on each in the right way.

Before a soft sensor goes live

- The test error on a period later than all modelling choices beats the last available laboratory or analyser value, in the units of the quality.
- The reconciliation used in training is the one used in operation, and its model is versioned.
- Every prediction carries an interval, a validity flag and the model version; invalid inputs produce invalid flags, not numbers.
- The maintenance policy, its thresholds and the owner of each action are written down; instrument faults go to maintenance, not to retraining.
- The model card states the intended use, the training period, the applicability domain and the known limitations.
- A shadow period on live data precedes the first use in a control loop.

In a nutshell: Deployment

1.
Run the soft sensor as a service beside the historian; read inputs and write prediction, interval and validity as tags; publish through the DCS.

2.
Make it robust to its inputs, traceable to model versions, and secure as part of the control system.

3.
Test the whole chain offline by replaying recorded data through the same runtime.

4.
Let the review decide from three signals — balances, applicability domain, laboratory — and record every decision with its reason.

Where we go next. The book ends here, where the work in a plant begins. The appendices collect the mathematics used throughout (chapter [A](https://complexsystemsintelligence.github.io/datareconciliation/book/a-mathematical-background.html#x24-156000A)), the interface of the package (chapter [B](https://complexsystemsintelligence.github.io/datareconciliation/book/b-api-reference.html#x25-163000B)) and the list of all examples with their scripts (chapter [C](https://complexsystemsintelligence.github.io/datareconciliation/book/c-the-example-gallery.html#x26-184000C)).
