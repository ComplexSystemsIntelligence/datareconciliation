"""Reconciliation reports in the spirit of the VDI 2048 guideline.

The report lists, for every variable, the measured value and its uncertainty,
the reconciled value and its (smaller) uncertainty, the standardised
adjustment, and the overall quality criterion (the global test statistic
against its chi-square limit). It reproduces the *calculations* described in
VDI 2048; it is not a certified implementation of the guideline.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from .gross import measurement_test
from .linear import ReconciliationResult

__all__ = ["uncertainty_report", "report_markdown"]


def uncertainty_report(res: ReconciliationResult, alpha: float = 0.05, coverage: float = 0.95) -> pd.DataFrame:
    """Variable-by-variable table with expanded uncertainties (coverage factor k)."""
    k = stats.norm.ppf(0.5 + coverage / 2)
    df = res.to_frame()
    df["U_meas"] = k * df["sigma"]
    df["U_rec"] = k * df["sigma_hat"]
    mt = measurement_test(res, alpha)
    df["z_adjustment"] = np.nan
    df.loc[mt.index, "z_adjustment"] = mt["z"].to_numpy()
    df["flag"] = ""
    df.loc[mt.index[mt["suspect"]], "flag"] = "suspect"
    out = df[["measured", "U_meas", "reconciled", "U_rec", "uncertainty_reduction_%",
              "z_adjustment", "flag", "status"]]
    return out.rename(columns={"U_meas": "U meas.", "U_rec": "U rec.", "uncertainty_reduction_%": "reduction %",
                               "z_adjustment": "z"})


def report_markdown(res: ReconciliationResult, title: str | None = "Reconciliation report", alpha: float = 0.05,
                    digits: int = 3) -> str:
    """Markdown report: quality criterion and the table of :func:`uncertainty_report`.
    ``title`` becomes a bold first line (no heading, so that the report can be
    embedded in documents with their own section structure)."""
    g, c, flag = res.global_test(alpha)
    tab = uncertainty_report(res, alpha).round(digits)
    head = ((f"**{title}**\n\n" if title else "") +
            f"Quality criterion (global test): {g:.{digits}f} against the {100 * (1 - alpha):.0f} % "
            f"limit {c:.{digits}f} with {res.dof} degrees of freedom: "
            f"{'gross error suspected' if flag else 'consistent with the stated uncertainties'}.\n\n"
            "Expanded uncertainties U at 95 % coverage.\n\n")
    return head + tab.to_markdown()
