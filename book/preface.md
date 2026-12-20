# Preface

> Every measurement is wrong, and every model is incomplete. Where the two meet they disagree, and for a long time the disagreement was treated as a nuisance: a balance that does not close, a report whose levels do not add up, a…

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/preface.html

## Preface



Every measurement is wrong, and every model is incomplete. Where the two meet they disagree, and for a long time the disagreement was treated as a nuisance: a balance that does not close, a report whose levels do not add up, a model that does not fit the plant. This book treats it as information. Data reconciliation, the subject of the book, turns the disagreement between redundant measurements and the laws they should obey into better values, estimates of what is not measured, honest statements of precision, and a diagnosis of the instruments and of the model.

The method grew up in chemical engineering, where the mass and energy balances of a plant offer the clearest example of redundancy, and its classical monographs were written for process engineers. The same mathematics is used, under other names, in the state estimation of power grids, the balancing of national accounts and material flows, the fusion of positioning systems and the reconciliation of forecasts. I have tried to write for this wider audience without losing the process engineer, who should recognise the plant on every page: the running examples are process units, but every method is stated first in the general form of measurements, constraints and uncertainty.

The book has four parts. The first lays the foundations: the error model and the assumptions it rests on, and the way a flowsheet becomes a set of equations whose structure decides, before any data are collected, what can be computed and what can be checked. The second develops reconciliation itself, from the linear case to nonlinear, dynamic and hierarchical problems, together with the treatment of biased meters, non-Gaussian errors and errors of the model, and the design of measurement networks. The third connects reconciliation with modelling: the estimation of model parameters, learning models and constraints from data, Bayesian and learning-based formulations, and the operation of reconciliation as a service over years. The fourth builds soft sensors on reconciled data: data-driven and hybrid inferential models, reconciliation in front of and beside them, monitoring and the applicability domain, adaptation and the lifecycle of model versions, and deployment in the plant’s information systems, ending with a complete case from the flowsheet to a soft sensor in operation. Its examples use the classical open benchmarks of the field — the debutanizer column and the sulphur recovery unit of Fortuna and co-workers and the Tennessee Eastman process — besides simulated processes with known truth.

Every method is implemented in the open-source Python package datareconciliation, and every figure that shows a computed result is produced by one of its example scripts. The listings in the text are excerpts of these scripts, with links to the online gallery and to notebooks that run in the browser. Most benchmarks are simulated with known true values, so that every number in the book can be checked against the truth, and the reader is encouraged to do so; the industrial benchmarks of Part IV are downloaded by the package on first use.

Each chapter opens with a short roadmap and a card that states the question it answers, what is given, what is assumed and what results. Concept figures and flowsheets are drawn in a uniform style: flowsheets with orthogonal lines in the manner of piping and instrumentation diagrams, measured streams with an instrument bubble, and the four classes of observability and redundancy in four colours that are kept throughout the book. Each chapter ends with a summary of its method.

The book builds on the research of the Complex Systems Research Group at the University of Pannonia, in particular on the work of Barbara Farsang on reconciliation in industrial practice and soft-sensor development, Gyula Dörgő on sensor placement, Pál Péter Hanzelik on the reconciliation of hierarchical predictions and the lifecycle of soft sensors, and András Rácz-Szabó on the reconciliation of positioning data. The research was supported by the National Research, Development and Innovation Office of Hungary (NKFIH) through project OTKA 143482.

Veszprém, December 2026 János Abonyi
