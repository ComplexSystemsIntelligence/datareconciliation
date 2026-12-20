"""Generate the appendices of the book: the API reference and the example index.

``chapters/B_api.tex``: every public object of every module, with its call
signature and the first sentence of its docstring. ``chapters/C_examples.tex``:
every gallery script with its title and the first book figure it produced.
Run after changing the API or the examples:  ``python book/build_appendices.py``.
"""

from __future__ import annotations

import ast
import importlib
import inspect
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
CHAPTERS = ROOT / "book" / "chapters"

MODULES = [
    ("datareconciliation.network", "Process networks"),
    ("datareconciliation.classify", "Observability and redundancy"),
    ("datareconciliation.linear", "Linear reconciliation"),
    ("datareconciliation.nonlinear", "Nonlinear reconciliation"),
    ("datareconciliation.thermo", "Thermodynamic relations"),
    ("datareconciliation.gross", "Gross-error detection"),
    ("datareconciliation.robust", "Robust reconciliation"),
    ("datareconciliation.dynamic", "Dynamic reconciliation"),
    ("datareconciliation.steady", "Steady-state detection"),
    ("datareconciliation.hierarchical", "Hierarchical reconciliation"),
    ("datareconciliation.design", "Measurement network design"),
    ("datareconciliation.placement", "Multi-objective sensor placement"),
    ("datareconciliation.identification", "Parameter estimation"),
    ("datareconciliation.learning", "Learning"),
    ("datareconciliation.bayes", "Bayesian reconciliation"),
    ("datareconciliation.monitor", "Monitoring"),
    ("datareconciliation.lifecycle", "Lifecycle"),
    ("datareconciliation.softsensors", "Soft sensors"),
    ("datareconciliation.plotting", "Figures"),
    ("datareconciliation.benchmarks", "Benchmarks"),
]

SECTIONS = {
    "01_introduction": ("Where models meet measurements", "ch:introduction"),
    "02_errors": ("Measurements, errors and assumptions", "ch:errors"),
    "03_models": ("From flowsheet to equations", "ch:models"),
    "04_linear": ("Linear reconciliation", "ch:linear"),
    "05_nonlinear": ("Nonlinear reconciliation", "ch:nonlinear"),
    "06_gross": ("Gross errors, non-Gaussian errors and model errors", "ch:gross"),
    "07_dynamic": ("Dynamic reconciliation", "ch:dynamic"),
    "08_hierarchical": ("Hierarchical and multi-scale reconciliation", "ch:hierarchical"),
    "09_design": ("Designing measurement networks", "ch:design"),
    "10_identification": ("Reconciliation and parameter estimation", "ch:identification"),
    "11_learning": ("Learning from reconciled data", "ch:learning"),
    "12_modern": ("Bayesian and learning-based reconciliation", "ch:modern"),
    "13_operation": ("Reconciliation in operation", "ch:operation"),
    "14_datadriven": ("Data-driven soft sensors", "ch:datadriven"),
    "15_beside": ("Reconciliation before and beside the soft sensor", "ch:beside"),
    "16_hybrid": ("Hybrid soft sensors", "ch:hybrid"),
    "17_monitoring": ("Monitoring, diagnosis and the applicability domain", "ch:monitoring"),
    "18_adaptation": ("Adaptive soft sensors and their lifecycle", "ch:adaptation"),
    "19_deployment": ("Deployment and a complete case", "ch:deployment"),
}

UNI = {"σ": r"$\sigma$", "Σ": r"$\Sigma$", "θ": r"$\theta$", "ξ": r"$\xi$", "–": "--", "—": "---", "×": r"$\times$", "≥": r"$\geq$", "≤": r"$\leq$", "²": r"$^2$", "−": "$-$",
       "→": r"$\rightarrow$", "…": r"\ldots{}", "ψ": r"$\psi$", "τ": r"$\tau$", "ρ": r"$\rho$", "δ": r"$\delta$"}


def tex(s: str) -> str:
    s = s.replace("\\", r"\textbackslash{}")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"),
                 ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        s = s.replace(a, b)
    s = s.replace(r"\textbackslash\{\}", r"\textbackslash{}")
    for a, b in UNI.items():
        s = s.replace(a, b)
    return s


def first_sentence(doc: str | None) -> str:
    if not doc:
        return ""
    para = doc.strip().split("\n\n")[0].replace("\n", " ")
    para = re.sub(r":math:`([^`]*)`", r"\1", para)
    para = re.sub(r":(class|func|meth|data|attr):`~?([^`]*)`", r"\2", para)
    para = para.replace("``", "")
    m = re.match(r"(.+?\.)(\s|$)", para)
    return (m.group(1) if m else para)[:220]


def api() -> str:
    out = [r"\chapter{API reference}\label{app:api}", r"\begin{roadmap}",
           "The public objects of the package, module by module, with their call signatures and the first "
           "sentence of their documentation. The complete reference with all parameters, attributes and examples "
           "is part of the online documentation.", r"\end{roadmap}", ""]
    for mod, title in MODULES:
        m = importlib.import_module(mod)
        names = getattr(m, "__all__", [])
        out.append(rf"\section{{{tex(title)}: \code{{{tex(mod)}}}}}")
        out.append(r"{\small\begin{longtable}{@{}>{\raggedright\arraybackslash}p{0.38\textwidth}"
                   r">{\raggedright\arraybackslash}p{0.58\textwidth}@{}}")
        out.append(r"\toprule Object & Purpose \\\midrule\endfirsthead\toprule Object & Purpose \\\midrule\endhead"
                   r"\bottomrule\endfoot")
        for n in names:
            obj = getattr(m, n, None)
            if obj is None or inspect.ismodule(obj):
                continue
            kind = "class" if inspect.isclass(obj) else ("function" if callable(obj) else "constant")
            doc = first_sentence(inspect.getdoc(obj)) if kind != "constant" else ""
            out.append(rf"\code{{{tex(n)}}} {{\footnotesize\color{{fcgray}}{kind}}} & {tex(doc)} \\[2pt]")
        out.append(r"\end{longtable}}")
        out.append("")
    return "\n".join(out)


def examples() -> str:
    used = set()
    boxes = {}                       # script path -> label of the first example box that shows it
    for f in sorted(CHAPTERS.glob("*.tex")):
        text = f.read_text(encoding="utf-8")
        used |= set(re.findall(r"\\exf(?:ig|here)?(?:\[[^\]]*\])?\{([^}]*)\}", text))
        for lab, body in re.findall(r"\\begin\{exbox\}\{([^}]*)\}(.*?)\\end\{exbox\}", text, re.S):
            for scr in re.findall(r"\\pysnippet\{examples/([^}]*)\.py\}", body):
                boxes.setdefault(scr, lab)
    out = [r"\chapter{The example gallery}\label{app:examples}", r"\begin{roadmap}",
           "Every method of the toolbox has at least one runnable example script. The scripts load or simulate "
           "their own data and produce the gallery of the online documentation, the Jupyter notebooks and every "
           "computed figure and code listing of this book. The tables list them by folder of \\code{examples/}, "
           "with the worked example of the book that shows each script.", r"\end{roadmap}", ""]
    for sec, (title, ch) in SECTIONS.items():
        folder = EXAMPLES / sec
        if not folder.exists():
            continue
        out.append(rf"\section{{{tex(title)}}}")
        out.append(rf"Folder \code{{examples/{tex(sec)}/}}. The methods are described in \cref{{{ch}}}.")
        out.append("")
        out.append(r"{\small\begin{longtable}{@{}>{\raggedright\arraybackslash}p{0.40\textwidth}"
                   r">{\raggedright\arraybackslash}p{0.41\textwidth}>{\raggedleft\arraybackslash}p{0.12\textwidth}@{}}")
        out.append(r"\toprule Script & Topic & Example \\\midrule\endfirsthead\toprule Script & Topic & Example \\"
                   r"\midrule\endhead\bottomrule\endfoot")
        for script in sorted(folder.glob("plot_*.py")):
            doc = ast.get_docstring(ast.parse(script.read_text(encoding="utf-8"))) or ""
            title_ = doc.strip().splitlines()[0] if doc else script.stem
            lab = boxes.get(f"{sec}/{script.stem}")
            ref = rf"\ref{{ex:{lab}}}" if lab else "---"
            out.append(rf"\code{{{tex(script.name)}}} & {tex(title_)} & {ref} \\[2pt]")
        out.append(r"\end{longtable}}")
        out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    (CHAPTERS / "B_api.tex").write_text(api(), encoding="utf-8")
    (CHAPTERS / "C_examples.tex").write_text(examples(), encoding="utf-8")
    print("wrote B_api.tex and C_examples.tex")
