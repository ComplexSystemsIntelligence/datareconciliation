"""Draw the banner of the documentation (docs/_static/banner.png).

Dark band of the house style of the series with the package name, the subtitle and, on
the right, the picture of reconciliation: pairs of measurements of the same flow
(vermilion) projected onto the model line (light blue) along the shortest path in units
of their uncertainty. Usage: python tools/make_banner.py
"""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "docs" / "_static"
BG = "#1B3A5C"


def font(weight):
    for name in ["Inter", "DejaVu Sans"]:
        try:
            font_manager.findfont(font_manager.FontProperties(family=name), fallback_to_default=False)
            return {"family": name, "weight": weight}
        except ValueError:
            continue
    return {"weight": weight}


def main():
    rng = np.random.default_rng(7)
    fig = plt.figure(figsize=(16, 4), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=BG)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 4)
    ax.axis("off")
    # model line x2 = x1 drawn across the right half, measurements around it
    t = np.linspace(8.9, 15.6, 60)
    ax.plot([8.6, 15.9], [0.5, 3.5], color="#56B4E9", lw=2.0, alpha=0.9)
    s1, s2 = 0.14, 0.28                      # the second meter is half as precise
    for u in t:
        xt = u
        yt = 0.5 + (u - 8.6) * (3.0 / 7.3)
        m = np.array([xt + rng.normal(0, s1), yt + rng.normal(0, s2)])
        # projection onto the line in the metric of diag(s1^2, s2^2)
        d = np.array([1.0, 3.0 / 7.3])
        p0 = np.array([8.6, 0.5])
        W = np.diag([s1**2, s2**2])
        a = np.array([-d[1], d[0]])          # normal of the line
        r = a @ (m - p0)
        proj = m - W @ a * r / (a @ W @ a)
        ax.plot([m[0], proj[0]], [m[1], proj[1]], color="white", lw=0.6, alpha=0.35)
        ax.plot(*m, "o", ms=4.2, color="#E8743B", alpha=0.95)
        ax.plot(*proj, "o", ms=2.6, color="white", alpha=0.9)
    ax.text(0.64, 2.35, "datareconciliation", color="white", fontsize=54, **font("bold"), va="center")
    ax.text(0.66, 1.3, "Data reconciliation in Python", color="white", fontsize=22,
            **font("normal"), va="center")
    fig.savefig(OUT / "banner.png", facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    main()
