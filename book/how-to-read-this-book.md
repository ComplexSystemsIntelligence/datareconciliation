# How to read this book

> The book is written to be read in order, but not every reader needs every chapter.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/how-to-read-this-book.html

## How to read this book



The book is written to be read in order, but not every reader needs every chapter. This guide shows how the parts depend on each other, suggests routes for different readers, and explains how the worked examples, the code and the data are organised.

### The structure

Figure [1] shows the four parts. Part I is the common ground: it introduces the idea with an everyday example, states the error model and its assumptions, and turns a flowsheet into equations whose structure decides what can be computed and checked. Part II develops reconciliation: the linear case, nonlinear and bilinear balances, gross errors and model errors, dynamic and hierarchical systems, and the design of measurement networks. Part III connects reconciliation with modelling: parameter estimation, learning constraints and models from reconciled data, Bayesian and learning-based variants, and operation over years. Part IV builds soft sensors on reconciled data, from data-driven and hybrid models to monitoring, adaptation and deployment.

![Figure 1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web0x.svg)

Figure 1. The structure of the book. Part I is needed by everything that follows; Part II can be read selectively after chapter [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004); Parts III and IV build on the linear and gross-error chapters (chapters [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004)and [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006)).

### Routes through the book

A first course.

Chapters 1 to 4 and [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) contain the core of the method: reconciliation of linear balances, observability and redundancy, and the detection of gross errors. With chapter [5](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-470005) they make a one-semester graduate course.

Process engineers in a plant.

After the core chapters, chapter [9](https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html#x13-850009) (where to put the meters), chapter [13](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-11900013) (running reconciliation for years) and the complete case of chapter [19](https://complexsystemsintelligence.github.io/datareconciliation/book/19-deployment-and-a-complete-case.html#x23-15200019).

Data scientists.

Chapters [1](https://complexsystemsintelligence.github.io/datareconciliation/book/01-where-models-meet-measurements.html#x5-70001), [2](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-130002) and [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004) for the idea and the estimator, then chapters [11](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10400011) and [12](https://complexsystemsintelligence.github.io/datareconciliation/book/12-bayesian-and-learning-based-reconciliation.html#x16-11000012) and Part IV; chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003) explains the structural questions that data alone do not answer.

Soft-sensor developers.

Part IV, after chapters [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004) and [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006). The companion book Soft Sensors in Python develops the soft-sensor side in full; the two books refer to each other where their subjects meet.

### Worked examples, code and data

Every important concept is introduced together with a worked example in a numbered, coloured box (Example 4.2 is the second example of chapter [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004)). Each box states the task, shows the computation as an excerpt of a runnable script, describes what we see in the printed results and the figure, and ends with the lesson. The scripts are part of the package: every listing carries a link to its page in the online gallery and to a notebook that runs in Google Colab, and every number quoted in the text is printed by the script that the box shows. The first examples are everyday ones; the later ones use a small set of benchmarks that run through the book.

Most benchmarks are simulated: the true values are known, so the errors of every estimate can be computed, and the text says so wherever it uses them. Several classical examples of the literature — the heat exchanger with a bypass and the ammonia plant of Narasimhan and Jordache [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999)], and the examples of Ripps and of Crowe and co-workers [[2](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@crowe1983)] — are reproduced with their published data, so that the numbers can be compared with the originals. Part IV adds three industrial data sets of soft-sensor research, which the package downloads on first use.

Boxes of other colours mark the algorithms (blue-grey), the summaries of a method at the end of a section (In a nutshell, green) and practical hints (orange). Each chapter opens with a short road map and a card that states its question, what is given, what is assumed and what results, and closes with a summary and the transition to the next chapter. The notation is listed on the next pages and is the same in the text, the code and the documentation.
