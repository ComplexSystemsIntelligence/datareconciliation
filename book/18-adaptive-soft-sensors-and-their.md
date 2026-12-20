# 18 Adaptive soft sensors and their lifecycle

> Processes change. Catalysts age, heat exchangers foul, feedstocks vary, instruments drift, and the relation a soft sensor learned slowly stops being true. This chapter is about keeping soft sensors right over years.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/18-adaptive-soft-sensors-and-their.html

## Chapter 18
Adaptive soft sensors and their lifecycle

Processes change. Catalysts age, heat exchangers foul, feedstocks vary, instruments drift, and the relation a soft sensor learned slowly stops being true. This chapter is about keeping soft sensors right over years. It distinguishes the kinds of change and the signals that reveal them, compares the classical adaptation mechanisms — bias update, moving windows, recursive PLS, just-in-time learning — on a benchmark where adaptation does not pay and on one where it is indispensable, and then describes the controlled alternative to continuous adaptation: discrete model versions that are retrained by rule, tested in the shadow of the production model and promoted on evidence. Reconciliation takes part at every step, because data that violate the balances must not train a model.

| Question | When and how should a soft sensor be updated, and how are updates kept under control? |
|---|---|
| Given | A soft sensor in operation; laboratory values arriving with a delay; balance statistics of its inputs |
| Assumptions | Changes are slow or occasional compared with the rate of laboratory values |
| Result | An adaptation mechanism matched to the change; versioned models with documented reasons for every change |
| In the package | RecursivePLS, MovingWindowRegressor, JustInTimeRegressor, RetrainPolicy, ModelRegistry, ModelCard, ShadowDeployment |
|  |

### 18.1 What changes, and how it shows

The machine-learning literature calls the degradation of a model by changes of its environment concept drift and distinguishes two kinds [[104](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@gama2014)]. In covariate shift the distribution of the inputs changes but their relation to the target stays: the plant moves to a new operating region. In concept drift proper the relation itself changes: the same inputs now mean a different quality. Both can be sudden (a new catalyst batch), gradual (deactivation, fouling) or recurring (seasons, feedstock campaigns). Kadlec, Grbić and Gabrys reviewed the adaptation mechanisms of soft sensors along these lines [[105](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kadlec2011)].

For a soft sensor whose inputs are reconciled, a third kind of change must be kept apart: a fault of an input instrument. It looks like concept drift to the model — the laboratory disagrees with the prediction — but the cure is a technician, not retraining. Table [18.1] lists the signals that tell the three apart; section [13.3](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-12200013.3) turned them into a policy.

Table 18.1. Signals that distinguish the kinds of change a soft sensor meets.

| change | signal | action |
|---|---|---|
| instrument fault | balance violations, a persistent suspect meter (chapter [15](https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html#x19-13100015)) | check the instrument; keep the data out of training |
| covariate shift | inputs outside the applicability domain (chapter [17](https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html#x21-14100017)) | flag predictions; collect laboratory data in the new region |
| concept drift | laboratory bias, falling interval coverage, with clean balances | adapt or retrain the model |
|  |

### 18.2 Adaptation mechanisms

Four mechanisms cover most of practice (fig. [18.1]).

Bias update.

The prediction is corrected by an exponentially weighted mean of the recent laboratory residuals. It adapts one number, the offset, and is the standard practice for inferential control loops.

Moving window.

The model is refitted on the last N labelled samples. It adapts everything, with a memory of exactly N samples.

Recursive PLS.

The means, variances and cross-products of the data are updated with every labelled sample with a forgetting factor λ, and the PLS regression is recomputed from them [[106](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@qin1998), [107](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@dayal1997)]. Its memory is about 1∕(1−λ) samples, and older samples fade instead of dropping out.

Just-in-time learning.

For every query a local model is fitted to the most similar stored samples [[108](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@cheng2004)]. It adapts by adding samples to the database, and it handles nonlinearity and recurring regimes, at the cost of a fit per prediction.

![Figure 18.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web31x.svg)

Figure 18.1. Four adaptation mechanisms and the labelled samples each of them uses for the current prediction (colour intensity: weight).

All four trade stability for plasticity. A short memory follows changes quickly but also learns the noise, the outliers and the collinearity of the latest samples; a long memory is stable but slow. The right memory depends on what changes and how fast, and the following two examples show that the answer can be “not at all” as well as “as fast as possible”.

### 18.3 When adaptation does not pay



Example 18.1 Adaptive H2S soft sensors

Task. Train the H2S soft sensor of example [17.3](https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html#x21-145002r3) on the first 4000 minutes and run it over the remaining six days with recursive PLS and moving windows of different memories. The analyser values arrive ten minutes late and use them for updating as soon as they arrive.

Computation.

```
def run_online(model, every=1):
    """Predict every minute; update with the analyser values as they arrive."""
    p = np.empty(len(test))
    for j, i in enumerate(test):
        p[j] = np.ravel(model.predict(Z[i : i + 1]))[0]
        k = i - delay  # the newest available analyser value
        if k >= start and k % every == 0:
            model.update(
                Z[k - every + 1 : k + 1], y[k - every + 1 : k + 1]
            )
    return p


rmse = lambda p: regression_metrics(y[test], p)["RMSE"]
static = make_pipeline(
    StandardScaler(), RidgeCV(np.logspace(-3, 3, 13))
).fit(Z[:start], y[:start])
p_static = static.predict(Z[test])
rpls = {
    lam: rmse(run_online(RecursivePLS(5, lam).fit(Z[:start], y[:start])))
    for lam in (0.995, 0.998, 0.999, 0.9995, 0.9999)
}
mw = {
    w: rmse(
        run_online(
            MovingWindowRegressor(
                make_pipeline(StandardScaler(), Ridge(1.0)),
                window=w,
                refit_every=60,
            ).fit(Z[:start], y[:start]),
            every=60,
        )
    )
    for w in (1000, 2000, 4000)
}
# bias update: exponentially weighted mean of the delayed analyser residuals
e = y - static.predict(Z)
bias, b = np.zeros(len(y)), 0.0
for i in range(start, len(y)):
    bias[i] = b
    b = 0.98 * b + 0.02 * e[i - delay]
print(
    f"static {rmse(p_static):.4f}, bias update "
    f"{rmse(p_static + bias[test]):.4f}"
)
print(
    "recursive PLS:",
    {f"{1 / (1 - k):.0f}": round(v, 4) for k, v in rpls.items()},
)
print("moving window:", {k: round(v, 4) for k, v in mw.items()})

```

Example 18_adaptation/plot_01_memory:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_01_memory.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/18_adaptation/plot_01_memory.ipynb)

What we see. No adaptive model beats the static one by a useful margin (fig. [18.2]). With memories of 1000 samples or more recursive PLS stays within a few percent of the static error (0.035 against 0.034); with shorter memories it becomes worse, 0.075 at a memory of 500 samples. The moving window behaves the same way, from 0.112 with 1000 samples to the static value with 4000. A bias update gains three percent. The reason is visible in fig. [17.4](https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html#x21-145034r4): the large errors of this soft sensor come in episodes in which the inputs leave the training region and the H2S concentration peaks. A model refitted on a few hundred samples of such an episode learns its peculiarities and extrapolates them into the next one. The change here is covariate shift, and adapting the regression does not cure it.

![Figure 18.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/18_adaptation/plot_01_memory_1.png)

Figure 18.2. Test error of adaptive H2S soft sensors as a function of their memory, compared with the static model and with a bias update. Short memories make the soft sensor worse.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/18_adaptation/plot_01_memory.ipynb)[Example `plot_01_memory.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_01_memory.html)

Lesson. Adaptation cannot cure covariate shift: a model refitted on a short episode learns its peculiarities and carries them into the next one.

### 18.4 When adaptation is indispensable

The melt-index reactor of section [16.3](https://complexsystemsintelligence.github.io/datareconciliation/book/16-hybrid-soft-sensors.html#x20-13900016.3) is now run for 60 days with a catalyst that slowly loses activity: the instantaneous ln ⁡MI falls by 0.006 per day, and a new catalyst batch on day 40 lowers it by a further 0.12. The online measurements see neither change; only the laboratory does, every four hours and one hour late. The hybrid soft sensor is trained on the first 15 days and run in five ways.



Example 18.2 Adaptation under catalyst deactivation

Task. Run the melt-index reactor for 60 simulated days with a slowly deactivating catalyst and a new batch on day 40, train the hybrid soft sensor on the first 15 days, and compare five ways of running it (table [18.2]).

Computation.

```
def run(model):
    """Predict every 6 min; a laboratory value is used 1 h after its sample was taken."""
    model.fit(F[first], lab[first])
    p, j = np.empty(len(df)), 0
    for i in range(len(df)):
        p[i] = np.ravel(model.predict(F[i : i + 1]))[0]
        if j < len(later) and i == later[j] + 10:
            model.update(
                F[later[j] : later[j] + 1], lab[later[j] : later[j] + 1]
            )
            j += 1
    return p


static = (
    LinearRegression(fit_intercept=False)
    .fit(F[first], lab[first])
    .predict(F)
)
pred = {
    "static": static,
    "recursive LS (memory 10)": run(RecursivePLS(3, forgetting=0.9)),
    "moving window (30)": run(
        MovingWindowRegressor(
            LinearRegression(fit_intercept=False), window=30
        )
    ),
    "just-in-time (30)": run(JustInTimeRegressor(Ridge(1e-6), k=30)),
}
bias, b, j = np.zeros(len(df)), 0.0, 0
for i in range(len(df)):
    bias[i] = b
    if j < len(later) and i == later[j] + 10:
        b = 0.7 * b + 0.3 * (lab[later[j]] - static[later[j]])
        j += 1
pred["bias update"] = static + bias
after = t >= 15 * 24
for k, p in pred.items():
    print(
        f"{k:25s}: RMSE of ln MI "
        f"{regression_metrics(df[’lnMI’][after], p[after])[’RMSE’]:.3f}"
    )

```

Example 18_adaptation/plot_02_drift:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_02_drift.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/18_adaptation/plot_02_drift.ipynb)

Table 18.2. Root-mean-square error ofln ⁡MIfrom day 15 to day 60 with a deactivating catalyst.

| soft sensor | RMSE |
|---|---|
| static hybrid | 0.272 |
| just-in-time, 30 neighbours | 0.172 |
| moving window, 30 laboratory values | 0.025 |
| recursive least squares, memory 10 | 0.023 |
| bias update | 0.021 |

What we see. Without adaptation the error grows with the age of the catalyst and jumps on day 40 (fig. [18.3]); over the 45 days it averages 0.27 in ln ⁡MI, about 30 percent of the melt index. Three mechanisms keep the error near the level of the laboratory, 0.02–0.03 (table [18.2]). The simplest is the best: the bias update matches the structure of the change, which shifts ln ⁡MIi by an offset, and adapting one number is less noisy than adapting three. Just-in-time learning fails because its notion of similarity is the inputs, and the inputs do not show the change: the most similar past samples are the old ones, from the time when the catalyst was fresh.

![Figure 18.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/18_adaptation/plot_02_drift_1.png)

Figure 18.3. Error of five melt-index soft sensors under a deactivating catalyst, with a new catalyst batch on day 40. The static model drifts away; bias update, recursive least squares and the moving window follow the change.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/18_adaptation/plot_02_drift.ipynb)[Example `plot_02_drift.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_02_drift.html)

Lesson. Adaptation pays when it models the change: a bias update follows an offset in the relation better than any mechanism that adapts more.

The two examples bracket the practice. Adaptation is a model of the change: it pays when the change is in the relation and of the kind the mechanism can follow, and it hurts when the change is in the inputs or faster than the laboratory can teach. The choice should be made on historical data with known events, like any other modelling choice, and re-examined when the plant changes.

### 18.5 Versions instead of continuous change

Continuous adaptation changes the model with every laboratory value, and after a year no one can say which model made a given prediction. Many plants prefer discrete, documented versions, a practice that the machine-learning community formalised as MLOps and CRISP-ML(Q) [[79](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@studer2021), [80](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kreuzberger2023)] and that Hanzelik, Kummer and Abonyi adapted to soft sensors running on edge devices [[109](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@hanzelik2022)]. Figure [18.4] shows the cycle. A version is trained on a documented period, described by a model card (purpose, inputs, training data fingerprint, validation metrics, reconciliation model, known limitations) and registered as a candidate. It runs in shadow beside the production version, on the same inputs, without being used. It is promoted only when the laboratory values collected in the shadow period favour it, and the version it replaces is archived. Every transition is recorded with its reason. Machine-learning systems accumulate hidden technical debt when such discipline is missing [[110](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@sculley2015)].

![Figure 18.4](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web32x.svg)

Figure 18.4. The lifecycle of a soft-sensor version: a review triggers retraining, the candidate runs in the shadow of the production version, and it is promoted only on the evidence of new laboratory values.

The comparison in the shadow period is a paired test: both versions predict the same laboratory samples, and the difference of their squared errors is tested for a mean greater than zero, the idea of the Diebold–Mariano test [[111](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@diebold1995)]. Laboratory samples a few hours apart are nearly independent; for closer samples the variance of the mean must account for autocorrelation.



Example 18.3 Versions of a melt-index soft sensor

Task. Run the melt-index reactor for 60 simulated days with two step changes that the online meters do not see — a new catalyst batch on day 25 and a change of the comonomer supplier on day 45 — and manage the soft sensor as discrete versions: retrain by rule, test in shadow with a paired test, promote on evidence.

Computation.

```
model, card, rmse_val = train(0, 15)
registry.promote(
    "melt-index", card.version, "production", "initial version"
)
events, shadow, shadow_end, records = , None, None, 
cand_card = None
for d in range(16, 60):
    recent = labelled[(day[labelled] >= d - 2) & (day[labelled] < d)]
    for i in labelled[
        (day[labelled] >= d - 1) & (day[labelled] < d)
    ]:  # the last day’s results
        records.append(
            {
                "day": day[i],
                "error": lab[i] - model.predict(F[i : i + 1])[0],
                "version": card.version,
            }
        )
    if (
        shadow is not None and d >= shadow_end
    ):  # end of the shadow period: compare
        idx = labelled[
            (day[labelled] >= shadow_end - 2)
            & (day[labelled] < shadow_end)
        ]
        shadow.predict(F[idx], lab[idx])
        v = shadow.verdict()
        if v["promote"]:  # the policy keeps the error scale of v1;
            registry.promote(
                "melt-index",
                cand_card.version,
                "production",
                f"shadow: RMSE {v[’rmse_challenger’]:.3f} vs "
                f"{v[’rmse_champion’]:.3f}, p={v[’p’]:.3g}",
            )
            model, card = (
                shadow.challenger,
                cand_card,
            )  # the new error stays on its card
        events.append(
            (
                d,
                f"v{cand_card.version} {’promoted’ if v[’promote’] else ’rejected’}",
            )
        )
        shadow = None
        continue
    if shadow is None:
        decision = policy.evaluate(
            0.0, lab[recent] - model.predict(F[recent]), rmse_val
        )
        if decision.action == "retrain":
            cand, cand_card, _ = train(d - 1, d, base=model)
            registry.promote(
                "melt-index",
                cand_card.version,
                "shadow",
                "; ".join(decision.reasons),
            )
            shadow, shadow_end = ShadowDeployment(model, cand), d + 2
            events.append((d, f"retrain: v{cand_card.version} in shadow"))
for d, e in events:
    print(f"day {d}: {e}")
print(
    registry.versions("melt-index")
    .sort_values("version")[["version", "stage", "metric_rmse_fit"]]
    .round(3)
    .to_string(index=False)
)

```

Example 18_adaptation/plot_03_lifecycle:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_03_lifecycle.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/18_adaptation/plot_03_lifecycle.ipynb)

What we see. The new catalyst batch lowers ln ⁡MIi by 0.15, the new comonomer supplier raises it by 0.10. Version 1 is trained on the first 15 days. A daily review applies the policy of section [13.3](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-12200013.3) to the laboratory errors of the last two days. On day 26 it asks for retraining; a candidate, recalibrated on the laboratory values of the last day, shadows the production model for two days and is promoted on day 28. The same happens after the second change, on days 47 and 49 (fig. [18.5]). The registry ends with three versions, each with its card, training period, fit error and the reasons for each transition. The policy keeps judging every version against the validated error scale of version 1, so that its thresholds do not move with each recalibration; the fit error of each new version stays on its own card.

![Figure 18.5](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/18_adaptation/plot_03_lifecycle_1.png)

Figure 18.5. Laboratory errors of the production version of the melt-index soft sensor over 60 days with two unseen step changes. Dotted lines: a candidate enters the shadow; solid lines: it is promoted.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/18_adaptation/plot_03_lifecycle.ipynb)[Example `plot_03_lifecycle.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_03_lifecycle.html)

Lesson. Discrete versions with recorded evidence make every change of a soft sensor traceable; the price is a delay of a few days, which the shadow test makes safe.

In a nutshell: Adaptive soft sensors and their lifecycle

1.
Tell instrument faults, covariate shift and concept drift apart: balance violations, the applicability domain and laboratory residuals point to different actions.

2.
Match the adaptation to the change: a bias update for offsets, recursive PLS or moving windows for changing relations, just-in-time learning for recurring regimes; none of them for covariate shift.

3.
Choose the memory on historical data with known events; short memories learn noise.

4.
For traceability, prefer discrete versions: retrain by rule, test in shadow with a paired test, promote on evidence, record every transition in a registry with model cards.

5.
Never train on data that violate the balances.

Where we go next. All pieces are now in place. Chapter [19](https://complexsystemsintelligence.github.io/datareconciliation/book/19-deployment-and-a-complete-case.html#x23-15200019) puts them together in one runtime and replays a month of operation of a soft sensor on the teaching plant, from the historian to the decisions of the review.
