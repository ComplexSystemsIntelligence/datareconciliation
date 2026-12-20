"""Generate docs/api/*.rst (autosummary stubs) from the public API of every module."""

from __future__ import annotations

import importlib
import inspect
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent / "api"
ROOT.mkdir(exist_ok=True)

SECTIONS = [
    ("datareconciliation.network", "Process networks", "FlowNetwork: units, streams, the incidence matrix and the flowsheet layout."),
    ("datareconciliation.classify", "Observability and redundancy", "Algebraic and graph-based classification of the variables, equivalent sets."),
    ("datareconciliation.linear", "Linear reconciliation", "Weighted least squares with linear constraints, the projection method, bounds and model-error covariance."),
    ("datareconciliation.nonlinear", "Nonlinear reconciliation", "Bilinear and nonlinear constraints: SQP, trust-region and successive linearisation."),
    ("datareconciliation.thermo", "Thermodynamic relations", "Antoine vapour pressures, Raoult equilibrium and polynomial enthalpies as constraints."),
    ("datareconciliation.gross", "Gross-error detection", "Global, nodal, measurement and GLR tests, serial elimination and power simulation."),
    ("datareconciliation.robust", "Robust reconciliation", "M-estimators (Huber, Fair, Cauchy, Hampel, Tukey) solved by IRLS."),
    ("datareconciliation.dynamic", "Dynamic reconciliation", "Kalman filters with constraints, the extended Kalman filter and moving-horizon estimation."),
    ("datareconciliation.steady", "Steady-state detection", "The R statistic of Cao and Rhinehart and steady windows."),
    ("datareconciliation.hierarchical", "Hierarchical reconciliation", "Hierarchies, summing matrices and WLS/MinT reconciliation of measurements and predictions."),
    ("datareconciliation.design", "Measurement network design", "Evaluation, enumeration, Pareto fronts, forward and backward greedy placement."),
    ("datareconciliation.placement", "Multi-objective sensor placement", "QR structure, information-matrix criteria, detection power, NSGA-II, MOGA and simulated annealing."),
    ("datareconciliation.identification", "Parameter estimation", "Errors-in-variables estimation of model parameters from reconciled data."),
    ("datareconciliation.learning", "Learning", "Iterative PCA, reconciling transformers, constraint projection of predictions, conformal intervals."),
    ("datareconciliation.bayes", "Bayesian reconciliation", "Gaussian posteriors with priors and bounded posterior sampling."),
    ("datareconciliation.monitor", "Monitoring", "Balance monitors, CUSUM, EWMA, Page-Hinkley and signal quality checks."),
    ("datareconciliation.lifecycle", "Lifecycle", "Model cards, registry and retraining policies."),
    ("datareconciliation.softsensors", "Soft sensors", "Benchmark data (debutanizer, SRU, Tennessee Eastman), lagged regressors, time-aware validation, hybrid and adaptive models, the applicability domain, uncertainty propagation and deployment."),
    ("datareconciliation.plotting", "Figures", "Flowsheets with orthogonal lines and reconciliation plots."),
    ("datareconciliation.benchmarks", "Benchmarks", "The teaching plant, the steam network, the heat exchanger, the CSTR and the polymerisation reactor."),
]


def kind(obj):
    if inspect.isclass(obj):
        return "class"
    if callable(obj):
        return "function"
    return "data"


def main():
    index = ["API reference", "=" * 13, "",
             "The public API of ``datareconciliation`` by module. Estimators that learn from data follow the scikit-learn "
             "conventions; the notation is the one of the :doc:`book <../book>`.", "",
             ".. toctree::", "   :maxdepth: 1", ""]
    for modname, title, blurb in SECTIONS:
        mod = importlib.import_module(modname)
        names = list(getattr(mod, "__all__", []))
        classes = [n for n in names if kind(getattr(mod, n)) == "class"]
        funcs = [n for n in names if kind(getattr(mod, n)) == "function"]
        data = [n for n in names if kind(getattr(mod, n)) == "data"]
        slug = modname.split(".")[-1]
        lines = [f"{title}", "=" * len(title), "", f".. currentmodule:: {modname}", "",
                 f".. automodule:: {modname}", "   :no-members:", "", blurb, ""]
        for heading, items, tmpl in [("Classes", classes, "autosummary/class.rst"),
                                     ("Functions", funcs, "autosummary/function.rst"), ("Constants", data, None)]:
            if not items:
                continue
            lines += [heading, "-" * len(heading), "", ".. autosummary::", "   :toctree: generated/"]
            if tmpl:
                lines.append(f"   :template: {tmpl}")
            lines.append("")
            lines += [f"   {n}" for n in items]
            lines.append("")
        (ROOT / f"{slug}.rst").write_text("\n".join(lines))
        index.append(f"   {slug}")
    (ROOT / "index.rst").write_text("\n".join(index) + "\n")
    print("api pages written")


if __name__ == "__main__":
    main()
