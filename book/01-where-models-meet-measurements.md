# 1 Where models meet measurements

> Instruments disagree with each other and with the laws they are supposed to obey, and the disagreement is information. This chapter shows, on one small example, what data reconciliation does with it;

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/01-where-models-meet-measurements.html

## Chapter 1
Where models meet measurements

Instruments disagree with each other and with the laws they are supposed to obey, and the disagreement is information. This chapter shows, on one small example, what data reconciliation does with it; places the method in the many fields where a model and redundant data meet; says what reconciliation is not; and introduces the book, the Python package and the examples that run through both.

### 1.1 Disagreement is information

Two instruments never agree. A flow meter on the inlet of a reactor and another on its outlet show different numbers, although nothing accumulates in between. The sub-meters of a factory add up to more than its electricity bill. A positioning system places a forklift half a metre inside a rack. An energy balance around a heat exchanger leaves a few kilowatts unaccounted for. Each of these disagreements is a small proof that something is wrong — and, read carefully, a measure of how wrong.

The reason is simple. Every measurement has an error, and the true values obey laws that are known exactly or nearly so: mass is conserved, parts add up to the whole, a vehicle stays in the aisle. When more is measured than the laws strictly need, the measurements over-determine the truth, and their disagreement with the laws carries information about their errors. Data reconciliation uses this information. It adjusts the measurements so that they obey the model, by as little as their uncertainty allows; it computes the quantities that are not measured; it tells how precise all results are; and it points at the measurements, and the parts of the model, that cannot be trusted.

### 1.2 The idea in one example

Before a trip you weigh yourself on the bathroom scale, weigh the suitcase on a hand-held luggage scale, and finally step on the bathroom scale again with the suitcase in your hand. Nobody needs a model to know what the three numbers should satisfy: you and the suitcase together weigh as much as the two separately. The readings, of course, do not obey this rule exactly, and the question of this book is already here in full: what are the best values of the three weights, and how much can we trust them?



Example 1.1 A bathroom scale and a suitcase

Task. The bathroom scale reads 72.4kg for you and 90.1kg for you with the suitcase; the luggage scale reads 18.9kg for the suitcase. The readings imply an imbalance of 72.4+18.9−90.1=1.2kg. The bathroom scale is known to be repeatable within about 0.3kg (one standard deviation), the cheap luggage scale within 0.6kg. The numbers are invented for the example.

Computation. The law myou+mcase−mboth=0 is a single linear constraint with the row (1,1,−1). We look for three weights that satisfy it and stay as close to the readings as possible, a deviation being counted in units of the scale’s standard deviation:

```
from datareconciliation import global_test, reconcile_linear

y = np.array([72.4, 18.9, 90.1])     # you, suitcase, you + suitcase (kg)
sigma = np.array([0.3, 0.6, 0.3])    # bathroom scale, luggage scale
A = np.array([[1.0, 1.0, -1.0]])     # m_you + m_case - m_both = 0

res = reconcile_linear(A, y, sigma, names=["you", "case", "both"])
print("imbalance:", round(float(A[0] @ y), 2), "kg")
print(res.to_frame()[["measured", "reconciled", "sigma_hat"]].round(2))
print("global test:", {k: round(v, 2) if isinstance(v, float) else v
                       for k, v in global_test(res).items()})

```

Example 01_introduction/plot_00_scale:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/01_introduction/plot_00_scale.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/01_introduction/plot_00_scale.ipynb)

What we see. The reconciled weights, 72.2, 18.1 and 90.3kg, add up exactly. The imbalance of 1.2kg was not split equally: the luggage scale, whose variance is four times larger, absorbs two thirds of it (0.8kg), each reading of the bathroom scale one sixth (0.2kg). The standard deviations of the estimates are smaller than those of the scales (0.27 and 0.35 instead of 0.3 and 0.6kg): every weight is now known both directly and through the two others. The global test statistic, 2.67, is below the 5 % critical value 3.84 of a χ2 variable with one degree of freedom, so an imbalance of 1.2kg is in line with the stated precision of the scales (fig. [1.1]).

![Figure 1.1](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/01_introduction/plot_00_scale_1.png)

Figure 1.1. Readings (grey) and reconciled weights (blue) with one standard deviation. The luggage scale, the least precise instrument, is corrected most, and all three estimates are more precise than the readings.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/01_introduction/plot_00_scale.ipynb)[Example `plot_00_scale.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/01_introduction/plot_00_scale.html)

Lesson. Reconciliation needs three things: measurements, their uncertainty, and a law the true values obey. It returns values that obey the law, moves the least reliable readings most, makes every value more precise, and tells whether the disagreement is plausible at all. If the global test had rejected, a scale would have been suspect — the subject of chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006).

The same reasoning, with a flow meter in place of the scales and a mass balance in place of the obvious law, is the everyday work of reconciliation in a process plant.

Two feeds are mixed, and three flow meters measure the two feeds and the mixed stream (fig. [1.2]). The meters read 61.2, 39.1 and 103.0kg∕h: taken at face value, the mixer creates 2.7kg∕h out of nothing. The balance F1+F2=F3 is certainly true, and the meters certainly have errors, with standard deviations of 1.0, 1.0 and 1.5kg∕h.

![Figure 1.2](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web1x.svg)

Figure 1.2. Three flow meters around a mixer (kg/h, with the standard deviations of the meters). The readings violate the mass balance by 2.7kg∕h.

Reconciliation looks for the flows that satisfy the balance and are closest to the readings, distance being measured in units of the meters’ uncertainty. For a single linear balance the answer can be written down: the imbalance r=y1+y2−y3=−2.7 is distributed over the meters in proportion to their variances,

| x^j=yj−σj2aj∑kak2σk2r,a=(1,1,−1), | (1.1) |
|---|---|

which gives 61.8353, 39.7353 and 101.5706kg∕h. The reconciled flows close the balance exactly — to be checked before rounding, since the values rounded to one decimal, 61.8 and 39.7, add up to 101.5 — and the least precise meter, F3, is corrected most.



Example 1.2 Three flow meters around a mixer

Task. Reconcile the readings of fig. [1.2] with the package, and see what the result contains besides the corrected flows. The readings are invented for the illustration.

Computation. A flowsheet is described by its units and streams; the package builds the balance from it, so the incidence row (1,1,−1) never has to be written by hand:

```
from datareconciliation import FlowNetwork, global_test, reconcile

net = FlowNetwork(
    {"F1": ("ENV", "M"), "F2": ("ENV", "M"), "F3": ("M", "ENV")}
)
y = {"F1": 61.2, "F2": 39.1, "F3": 103.0}
sigma = {"F1": 1.0, "F2": 1.0, "F3": 1.5}
res = reconcile(net, y, sigma)
print(
    res.to_frame()[
        ["measured", "sigma", "reconciled", "sigma_hat", "adjustment"]
    ].round(4)
)
x = res.x_hat
print(
    f"balance before rounding: {x[0]:.4f} + {x[1]:.4f} - {x[2]:.4f} = "
    f"{x[0] + x[1] - x[2]:.1e}"
)
print(global_test(res))

```

Example 01_introduction/plot_01_first_session:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/01_introduction/plot_01_first_session.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/01_introduction/plot_01_first_session.ipynb)

What we see. The flows agree with the formula above to all printed digits. Each reconciled flow is more precise than its meter: the standard deviations drop from 1.0 to 0.87kg∕h for the feeds and from 1.5 to 1.03kg∕h for the mixed stream, because each flow is now known twice, from its own meter and from the two others through the balance (fig. [1.3]). The global test statistic is γ=1.7153; with one degree of freedom its 5 % critical value is 3.84, so the imbalance of 2.7kg∕h is plausible for meters of this precision.

![Figure 1.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/01_introduction/plot_01_first_session_1.png)

Figure 1.3. Measured (grey) and reconciled (blue) flows of the mixer with their standard deviations. The reconciled values close the balance and are more precise than the meters.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/01_introduction/plot_01_first_session.ipynb)[Example `plot_01_first_session.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/01_introduction/plot_01_first_session.html)

Lesson. The package turns a flowsheet and the precision of its meters into the reconciled flows, their uncertainty and a test of the whole — the three outputs that the rest of the book develops for larger and harder problems.

The rest of the book generalises this example in every direction: to networks with hundreds of streams and unmeasured flows, to nonlinear models, to moving systems, to biased meters and wrong models, to the choice of the meters, and to the models that are built from the reconciled data.

### 1.3 Where models meet measurements

The mixer is a process-engineering example, and process engineering is where reconciliation was developed: Kuehn and Davidson reconciled the material balance of a refinery in 1961 [[3](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kuehn1961)], and the monographs of the field were written for chemical plants [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999), [4](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@romagnoli2000), [5](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@veverka1997), [6](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@bagajewicz2010)]. But the problem — a model, redundant measurements, uncertainty — appears wherever models and data meet, often under another name (table [1.1]).

Table 1.1. Fields where a model and redundant measurements meet, and what plays the role of the constraints.

| Field | Constraints | Name, reference |
|---|---|---|
| Process plants | mass, component and energy balances; equilibria | data reconciliation [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999)] |
| Acceptance tests of power plants | balances of the test boundary | VDI 2048 [[7](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@vdi2048)] |
| Mineral processing, material flow analysis | mass balances of circuits and economies | mass balancing, MFA [[8](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@cencic2016)] |
| Power grids | Kirchhoff laws, network equations | state estimation [[9](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@schweppe1970),[10](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@abur2004)] |
| Positioning and navigation | geometry, kinematics, layout | sensor fusion [[11](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@racz2024)] |
| National accounts, energy statistics | accounting identities | balancing [[12](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@stone1942)] |
| Forecasts on several levels | aggregation, hierarchies | forecast reconciliation [[13](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@hyndman2011),[14](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@athanasopoulos2024)] |
|  |

The book uses one language for all of them: measurements, with an error model; constraints, which the true values obey; and uncertainty, which weighs the two. Process plants supply the running examples, because their balances are the clearest instance and because a process engineer should find the plant at once. But every chapter states its method in the general form first, and several examples come from elsewhere: the positioning system of a warehouse (section [5.5](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-530005.5)), the metering hierarchy of a site (chapter [8](https://complexsystemsintelligence.github.io/datareconciliation/book/08-hierarchical-and-multi-scale-reconciliation.html#x12-800008)), and the reconciliation of the predictions of models (section [8.4](https://complexsystemsintelligence.github.io/datareconciliation/book/08-hierarchical-and-multi-scale-reconciliation.html#x12-840008.4)).

### 1.4 What reconciliation is not

Three neighbouring techniques are easily confused with reconciliation. Filtering smooths one signal using its own past; it reduces noise but cannot detect a bias, because a biased signal is perfectly smooth. Reconciliation compares different signals through a model and finds exactly what filtering cannot. Rule-based data cleaning removes values outside limits or frozen signals; it is a necessary first step (section [13.1](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-12000013.1)), but it cannot tell which of two plausible meters is wrong. Model fitting adjusts a model to the data; reconciliation adjusts the data to the model. The two meet when the model has parameters (chapter [10](https://complexsystemsintelligence.github.io/datareconciliation/book/10-reconciliation-and-parameter-estimation.html#x14-9800010)) or is learned from the data (chapter [11](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10400011)), and the book treats these meetings explicitly.

Reconciliation also has hard limits, set by the structure of the problem. It cannot correct a measurement that nothing else checks, it cannot compute a quantity that the measurements do not determine, and it cannot tell apart two errors that change the balances in the same way. These limits are known before any data are collected (chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003)), which is what makes the design of measurement networks possible (chapter [9](https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html#x13-850009)).

### 1.5 The book and the package

The book ends where the work of an engineer in a plant begins. Its last chapter replays a month of operation of a soft sensor on the plant of chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003): a meter fails, the catalyst is changed, the plant moves into a region it has never been in, and each time the question is the one of the mixer above, asked every day — do the model and the measurements still agree, and if not, is it the instrument, the model or the process that changed? The reader who has worked through the chapters can answer it without help, and chapter [19](https://complexsystemsintelligence.github.io/datareconciliation/book/19-deployment-and-a-complete-case.html#x23-15200019) checks the answers.

The structure of the book is drawn in fig. [1](https://complexsystemsintelligence.github.io/datareconciliation/book/how-to-read-this-book.html#x3-3001r1) of the reading guide. Part I lays the foundations: how measurements go wrong and what reconciliation assumes about it (chapter [2](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-130002)), and how a flowsheet becomes a set of equations whose structure decides what can be computed and checked (chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003)). Part II develops reconciliation itself: linear (chapter [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004)), nonlinear (chapter [5](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-470005)) and dynamic (chapter [7](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-740007)), the treatment of gross errors, non-Gaussian errors and model errors (chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006)), hierarchies across structure and time (chapter [8](https://complexsystemsintelligence.github.io/datareconciliation/book/08-hierarchical-and-multi-scale-reconciliation.html#x12-800008)), and the design of measurement networks (chapter [9](https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html#x13-850009)). Part III connects reconciliation with modelling: parameter estimation (chapter [10](https://complexsystemsintelligence.github.io/datareconciliation/book/10-reconciliation-and-parameter-estimation.html#x14-9800010)), learning models and constraints from reconciled data (chapter [11](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10400011)), Bayesian and learning-based variants (chapter [12](https://complexsystemsintelligence.github.io/datareconciliation/book/12-bayesian-and-learning-based-reconciliation.html#x16-11000012)), and operation over the long run (chapter [13](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-11900013)). Part IV builds soft sensors on reconciled data: data-driven sensors and their validation (chapter [14](https://complexsystemsintelligence.github.io/datareconciliation/book/14-data-driven-soft-sensors.html#x18-12400014)), reconciliation in front of and beside the model (chapter [15](https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html#x19-13100015)), hybrid sensors (chapter [16](https://complexsystemsintelligence.github.io/datareconciliation/book/16-hybrid-soft-sensors.html#x20-13600016)), monitoring and the applicability domain (chapter [17](https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html#x21-14100017)), adaptation and the lifecycle of model versions (chapter [18](https://complexsystemsintelligence.github.io/datareconciliation/book/18-adaptive-soft-sensors-and-their.html#x22-14600018)), and deployment with a complete case (chapter [19](https://complexsystemsintelligence.github.io/datareconciliation/book/19-deployment-and-a-complete-case.html#x23-15200019)).

Every method of the book is implemented in the Python package datareconciliation, released under the MIT license and installed from a tagged version on GitHub (the installation page of the documentation gives the command for the current version). The package builds on NumPy, SciPy, pandas, scikit-learn and NetworkX; its estimators that learn from data follow the scikit-learn conventions, so they compose with the rest of the Python ecosystem. Every figure of the book that shows a computed result is produced by an example script of the package, and every code listing is an excerpt of such a script, marked with links to its page in the online gallery and to a notebook that runs in Google Colab. The examples use a small set of benchmarks that run through the book: the teaching plant introduced in chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003), a steam network of the size of the classical gross-error studies, a heat exchanger, a flash drum, an exothermic reactor, a warehouse positioning system, a metering hierarchy and a polymerisation reactor with grade changes. All are simulated with known true values, so every number can be checked against the truth. Part IV adds three industrial benchmarks of soft-sensor research: the debutanizer column and the sulphur recovery unit of Fortuna and co-workers [[15](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@fortuna2007)], and the Tennessee Eastman process [[16](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@downs1993)].

The book stands on a tradition of half a century. The monographs of Narasimhan and Jordache [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999)], Romagnoli and Sánchez [[4](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@romagnoli2000)], Veverka and Madron [[5](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@veverka1997)] and Bagajewicz [[6](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@bagajewicz2010)] cover the process-engineering side in depth, and VDI 2048 states it as an engineering guideline [[7](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@vdi2048)]; several of their worked examples are reproduced in the following chapters with the package, so that the reader can compare the numbers with the originals. The same mathematics appears as state estimation in power systems, presented by Abur and Expósito [[10](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@abur2004)], and as forecast reconciliation in statistics, reviewed by Athanasopoulos and co-workers [[14](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@athanasopoulos2024)].

In a nutshell: Where models meet measurements

1.
Measurements disagree with each other and with the laws they should obey; when more is measured than the laws need, the disagreement is information.

2.
Reconciliation finds the values that obey the laws and are closest to the measurements in units of their uncertainty; it moves the least reliable readings most, makes every value more precise and tests whether the disagreement is plausible.

3.
The same problem appears as state estimation, mass balancing, national-accounts balancing and forecast reconciliation; reconciliation is not filtering, not fitting and not a substitute for calibration.

4.
It is limited by structure: it cannot check a measurement that nothing else checks, nor compute what the measurements do not determine.

Where we go next. Both examples of this chapter rested on assumptions that were stated in one sentence: the errors are random, unbiased and of known variance, and the law is exact. Chapter [2](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-130002) takes these assumptions apart, shows how real measurements violate them, and explains where the variances come from.
