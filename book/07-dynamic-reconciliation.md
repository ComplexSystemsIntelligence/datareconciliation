# 7 Dynamic reconciliation

> Plants are rarely at steady state, and steady-state reconciliation applied to a moving plant mistakes accumulation for measurement error.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html

## Chapter 7
Dynamic reconciliation

Plants are rarely at steady state, and steady-state reconciliation applied to a moving plant mistakes accumulation for measurement error. This chapter first shows how to recognise steady periods and what goes wrong outside them, then makes the model dynamic: an inventory balance turns reconciliation into the Kalman filter, and a nonlinear model with bounds turns it into moving-horizon estimation, the modern standard of dynamic reconciliation. The examples are a storage tank and the exothermic reactor that serves as the nonlinear benchmark of the estimation literature.

| Question | How are measurements reconciled when the system moves? |
|---|---|
| Given | Time series of measurements; a dynamic modelxk+1=f(xk,uk)+wk,yk=h(xk)+vk |
| Assumptions | Process noisewkand measurement noisevkwith covariancesQandR; known inputs; bounds on the states |
| Result | Steady periods; filtered and smoothed estimates of measured and unmeasured states, including unknown disturbances |
| In the package | steady_state_mask, KalmanFilter, ExtendedKalmanFilter, MovingHorizonEstimator |
|  |

### 7.1 Steady state or not



Example 7.1 Steady-state reconciliation during a load change

Task. Simulate eight hours of the teaching plant at one sample per minute, with a 10 percent load step after three hours and a separator that responds with a time constant of 20 minutes; reconcile every sample with the steady-state model, and run the R statistic of Cao and Rhinehart on the separator inflow to detect the transient.

Computation.

```
steady = steady_state_mask(Y[:, 2], r_crit=2.0)
rejects = np.array(
    [global_test(reconcile_linear(B, y, sigma))["gross_error"] for y in Y]
)
print("samples judged steady: %d of %d" % (steady.sum(), len(t)))
print(
    "global test rejects: %.0f %% of steady samples, %.0f %% of transient "
    "samples"
    % (100 * rejects[steady].mean(), 100 * rejects[~steady].mean())
)

```

Example 07_dynamic/plot_01_steady_state:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/07_dynamic/plot_01_steady_state.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/07_dynamic/plot_01_steady_state.ipynb)

What we see. In the steady periods the global test rejects in 5 percent of the samples, its nominal false-alarm rate. In the transient it rejects in 58 percent: the accumulation in the separator is read as a gross error, and the reconciled values are wrong in a systematic way. (fig. [7.1]).

![Figure 7.1](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/07_dynamic/plot_01_steady_state_1.png)

Figure 7.1. A 10 percent load increase of the teaching plant. Top: the separator inflow and its outflows; they differ while the level settles. Bottom: the global test of sample-by-sample steady-state reconciliation, which rejects mostly in the transient (shaded) detected by the R statistic.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/07_dynamic/plot_01_steady_state.ipynb)[Example `plot_01_steady_state.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/07_dynamic/plot_01_steady_state.html)

Lesson. A steady-state model blames the meters for every accumulation. Either reconcile only where the plant is steady, or put the accumulation into the model.

Two practical answers exist. The first is to reconcile only where the plant is steady. Steady-state detection tests whether a signal is drifting; the R statistic of Cao and Rhinehart compares two estimates of the variance, one from the deviations around an exponentially filtered mean and one from successive differences, whose ratio is near one for a steady signal and grows when the signal moves [[46](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@cao1995)]. Industrial reconciliation packages reconcile averages over steady windows of an hour or a shift, which also reduces the random errors by averaging. The second answer, the subject of the rest of the chapter, is to put the accumulation into the model.

### 7.2 Inventory balances and the Kalman filter

A storage tank receives a feed Fin and supplies a consumer Fout; the inflow, the outflow and the level, converted to the mass M in the tank, are measured every minute. The tank balance

| Mk+1=Mk+Δt(Fin,k−Fout,k) | (7.1) |
|---|---|

is a dynamic constraint: the flows need not be equal, but their difference must match the change of the inventory. Mah, Stanley and Downing formulated the reconciliation of flows and inventories in exactly these terms [[26](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@mah1976)]. Treating the flows as states that change slowly, as random walks Fk+1=Fk+wk, gives a linear state-space model

| xk+1=Fxk+wk,yk=Hxk+vk,x=[MFin],F=[1Δt−Δt010], | (7.2) |
|---|---|

with process noise wk∼N(0,Q) and measurement noise vk∼N(0,R).

The Kalman filter [[47](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kalman1960)] is reconciliation applied recursively. At every step it predicts the state from the model, x^k|k−1=Fx^k−1 with covariance Pk|k−1=FPk−1FT+Q, and then reconciles the prediction with the new measurement exactly as in chapter [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004): the prediction plays the role of one more measurement with covariance Pk|k−1, and the gain Kk=Pk|k−1HT(HPk|k−1HT+R)−1 weighs the two. Equality constraints that hold at every instant, such as a steady node inside a dynamic network, can be imposed on each estimate by the same projection as in ([4.3](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-38002r3)), with the filter covariance in place of Σ [[48](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@simon2002)]. The ratio Q∕R is the tuning knob: a small Q trusts the model and smooths more, a large one follows the measurements.



Example 7.2 Reconciling a storage tank

Task. Simulate six hours of the tank with two step changes of the feed and an oscillating demand, meters with errors of about 2t∕h, and compare the raw meters, steady-state reconciliation and the Kalman filter.

Computation.

```
dt = 1 / 60  # h (one-minute samples)
n = 360
t = np.arange(n) * dt
F_in = 50 + 8 * (t > 2) - 5 * (t > 4)  # t/h, two step changes
F_out = 50 + 3 * np.sin(2 * np.pi * t / 3)  # consumer demand
M = 40 + np.concatenate([[0], np.cumsum((F_in - F_out)[:-1] * dt)])
sd = np.array([0.4, 2.0, 2.0])  # inventory (t), inflow and outflow (t/h)
Y = np.column_stack([M, F_in, F_out]) + rng.normal(0, sd, (n, 3))

kf = KalmanFilter(
    F=np.array([[1, dt, -dt], [0, 1, 0], [0, 0, 1]]),
    H=np.eye(3),
    Q=np.diag([1e-6, 0.5, 0.5]),
    R=np.diag(sd**2),
    x=Y[0],
    P=np.diag(sd**2),
)
est = kf.run(Y).iloc[:, :3].to_numpy()
ss = np.array(
    [
        reconcile_linear(np.array([[1.0, -1.0]]), y[1:], sd[1:]).x_hat
        for y in Y
    ]
)
for name, j in [("inflow", 1), ("outflow", 2)]:
    true = (F_in, F_out)[j - 1]
    print(
        f"{name:8s} RMS error  raw "
        f"{np.sqrt(np.mean((Y[:, j] - true) ** 2)):.2f}"
        f"  steady-state {np.sqrt(np.mean((ss[:, j - 1] - true) ** 2)):.2f}"
        f"  Kalman {np.sqrt(np.mean((est[:, j] - true) ** 2)):.2f} t/h"
    )

```

Example 07_dynamic/plot_02_inventory_kalman:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/07_dynamic/plot_02_inventory_kalman.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/07_dynamic/plot_02_inventory_kalman.ipynb)

What we see. Steady-state reconciliation, which forces the inflow and the outflow to be equal, is worse than the raw meters, with root-mean-square errors above 3t∕h: whenever the level moves, it averages two flows that are genuinely different. The Kalman filter uses the level as the link between them and halves the error of both flows, to 0.9 and 0.8t∕h.

![Figure 7.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/07_dynamic/plot_02_inventory_kalman_1.png)

Figure 7.2. Inflow and outflow of a storage tank: measured (grey), reconciled with the steady-state model (orange), estimated by the Kalman filter with the inventory balance (blue), and true (dashed).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/07_dynamic/plot_02_inventory_kalman.ipynb)[Example `plot_02_inventory_kalman.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/07_dynamic/plot_02_inventory_kalman.html)

Lesson. The inventory is the link between flows that are genuinely different; a filter that uses it reconciles the flows without pretending that the plant is steady.

### 7.3 Nonlinear dynamics and moving-horizon estimation

The extended Kalman filter (EKF) carries the recursion to nonlinear models by linearising f and h at the current estimate. It is cheap and often good, but it has two weaknesses that matter for reconciliation: the simplest way to impose bounds is to clip the estimate after the update, a pragmatic fix without a statistical justification, and a poor linearisation can make it converge slowly or to a wrong state [[49](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@haseltine2005)].

Moving-horizon estimation (MHE) treats the last N+1 states as the unknowns of one reconciliation problem,

| min⁡xk−N,…⁡,xk‖xk−N−x¯k−N‖P−12+∑i=k−Nk−1‖xi+1−f(xi,ui)‖Q−12+∑i=k−Nk‖yi−h(xi)‖R−12 | (7.3) |
|---|---|

subject to xmin≤xi≤xmax, and moves the window forward by one sample at every step [[50](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@rao2003)]. The three terms are the three sources of information: the arrival cost, which summarises the data before the window by a prior x¯k−N with covariance P; the model, as a soft constraint with the process-noise covariance; and the measurements. Problem ([7.3]) is dynamic data reconciliation in the sense of Liebman, Edgar and Lasdon [[51](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@liebman1992)] and Albuquerque and Biegler [[52](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@albuquerque1996)]; the Kalman filter is its special case for linear models, no bounds and a horizon of one sample. More generally, for a linear model without bounds and with the exact arrival cost (the Kalman filter’s estimate and covariance at the start of the window), MHE returns the Kalman-filter estimate of the last state for every horizon length; the horizon matters only when bounds, nonlinearity or an approximate arrival cost come into play. With bounds and nonlinear models MHE is a nonlinear least-squares problem, which the package solves with SciPy’s bounded trust-region solver; plant-scale problems use IPOPT through CasADi or Pyomo.

The CSTR benchmark. The exothermic reactor of Seborg et al. [[53](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@seborg2016)] has the concentration CA and the temperature T as states. The temperature is measured every 0.1 minutes with a standard deviation of 0.5K; the concentration only by an analyser every two minutes with a standard deviation of 0.03mol∕L. After six minutes the feed concentration drops from 1.0 to 0.75mol∕L, and the reaction cannot sustain itself: the reactor extinguishes, its temperature falls from 350 to 321K and the concentration rises from 0.50 to 0.68mol∕L. The feed concentration is not measured; both estimators add it to the states as a random walk, so that it is reconciled along with them.



Example 7.3 EKF and MHE on an extinguishing reactor

Task. Estimate the states of the CSTR and the unmeasured feed concentration with the extended Kalman filter and with moving-horizon estimation, from the frequent temperature measurements and the sparse analyser readings, through the extinction of the reaction.

Computation.

```
dt = 0.1
plant = CSTR()
sim = simulate_cstr(
    t_end=20.0,
    dt=dt,
    CAf=lambda t: 1.0 if t < 6 else 0.75,
    Tc=300.0,
    noise={"T": 0.5, "CA": 0.03},
    seed=4,
)
analyser = np.arange(len(sim)) % 20 == 0  # concentration every 2 minutes
Y = np.column_stack(
    [sim["T_meas"], np.where(analyser, sim["CA_meas"], np.nan)]
)


def f(x):  # x = (CA, T, CAf): one sampling interval
    sol = solve_ivp(
        plant.rhs,
        (0, dt),
        x[:2],
        args=(x[2], 350.0, 300.0),
        rtol=1e-6,
        atol=1e-8,
    )
    return np.r_[sol.y[:, -1], x[2]]


def h(x):
    return np.array([x[1], x[0]])


Q, R = np.diag([1e-6, 1e-3, 2e-4]), np.diag([0.5**2, 0.03**2])
x0, P0 = np.array([0.6, 345.0, 0.9]), np.diag([0.05, 4.0, 0.05])
lo, hi = np.array([0.0, 250.0, 0.0]), np.array([2.0, 450.0, 2.0])
ekf = ExtendedKalmanFilter(
    f, h, Q, R, x0.copy(), P0.copy(), lower=lo, upper=hi
)
e = ekf.run(Y, names=["CA", "T", "CAf"])
mhe = MovingHorizonEstimator(
    f, h, Q, R, x0, P0, horizon=15, lower=lo, upper=hi
)
m = mhe.run(Y, names=["CA", "T", "CAf"])
for name, est in [("EKF", e), ("MHE", m)]:
    print(
        f"{name}: RMS error CA {np.sqrt(np.mean((est[’CA’] - sim[’CA’]) ** 2)):.4f} mol/L,"
        f" CAf {np.sqrt(np.mean((est[’CAf’] - sim[’CAf’]) ** 2)):.4f} mol/L"
    )

```

Example 07_dynamic/plot_03_mhe_cstr:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/07_dynamic/plot_03_mhe_cstr.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/07_dynamic/plot_03_mhe_cstr.ipynb)

![Figure 7.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/07_dynamic/plot_03_mhe_cstr_1.png)

Figure 7.3. Estimates of the reactor concentration (top) and of the unmeasured feed concentration (bottom) by the extended Kalman filter (orange) and moving-horizon estimation with a 15-sample window (blue); dashed: true values, dots: analyser readings every two minutes.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/07_dynamic/plot_03_mhe_cstr.ipynb)[Example `plot_03_mhe_cstr.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/07_dynamic/plot_03_mhe_cstr.html)

What we see. Both estimators track the extinction and identify the drop of the feed concentration within a minute or two, from the temperature alone between analyser readings (fig. [7.3]). Their errors are close: 0.017mol∕L for the reactor concentration with both, 0.052 and 0.050mol∕L for the feed concentration. This is the typical result for a well-instrumented, mildly constrained system, and it is worth stating plainly: MHE is not automatically more accurate than the EKF. Its advantages are elsewhere. It handles bounds as constraints of the problem rather than by clipping, which matters when estimates live near their limits (concentrations near zero, valve positions near saturation); it can use measurements that arrive late or at irregular times, since every measurement is simply a term in the window; and it extends naturally to robust losses and to unknown parameters, the subject of chapter [10](https://complexsystemsintelligence.github.io/datareconciliation/book/10-reconciliation-and-parameter-estimation.html#x14-9800010). Its price is computation: one nonlinear program per sample instead of one matrix update.

Lesson. MHE is not automatically more accurate than the EKF; its strengths are bounds, irregular measurements and extensions, and its price is one nonlinear program per sample.

Gross errors in dynamic reconciliation. The tests of chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) carry over to the innovations yk−h(x^k|k−1) of the filter: under the null hypothesis their normalised squares are χ2 distributed, and a bias shows up as a persistent shift [[54](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1988)]. In MHE a robust loss on the measurement term plays the role of the robust estimators of section [6.4](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-690006.4).

In a nutshell: Dynamic reconciliation

1.
Test for steady state (R statistic); reconcile steady windows with the steady-state model, never transients.

2.
If accumulation matters, write the inventory balances as a state-space model; treat slowly varying flows and disturbances as random-walk states.

3.
Linear model, no bounds: Kalman filter, with the equality-constraint projection where needed. Tune Q against R.

4.
Nonlinear model or bounds: EKF as a fast baseline, MHE ([7.3]) when bounds, irregular measurements or robustness matter.

5.
Monitor the innovations as the dynamic counterpart of the residual tests.

Where we go next. Dynamics adds a time axis to the constraints. Chapter [8](https://complexsystemsintelligence.github.io/datareconciliation/book/08-hierarchical-and-multi-scale-reconciliation.html#x12-800008) adds a different kind of structure: quantities measured on several levels of aggregation — meters and sub-meters, hours and days, products and plants — whose sums must agree.
