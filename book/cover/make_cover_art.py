"""Generate the cover artwork of the book from a real reconciliation run.

Two hundred noisy measurements of a two-variable system whose true values lie on
a curved model, y2 = f(y1), are reconciled one by one with the weighted
least-squares problem of the book. Each measurement (vermilion) is joined by a
thin line to its reconciled value (bluish green) on the model curve. Because the
first variable is measured three times more precisely than the second, the lines
are not perpendicular to the curve: reconciliation moves the imprecise
coordinate more. Output: ``cover_art.png`` (transparent background).

Usage: python book/cover/make_cover_art.py
"""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from datareconciliation import reconcile_nonlinear  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent


def model(x):
    return np.array([x[1] - (0.55 * np.sin(1.3 * x[0]) + 0.12 * x[0] ** 2)])


def main(out=HERE / "cover_art.png", W=21.0, H=19.0, n=200, seed=3):
    rng = np.random.default_rng(seed)
    t = np.sort(rng.uniform(-3.2, 3.2, n))
    truth = np.column_stack([t, 0.55 * np.sin(1.3 * t) + 0.12 * t ** 2])
    sigma = np.array([0.08, 0.24])
    Y = truth + rng.normal(0, sigma, truth.shape)
    X = np.array([reconcile_nonlinear(model, y, sigma, x0=y).x_hat for y in Y])
    fig = plt.figure(figsize=(W / 2.54, H / 2.54), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor("none")
    fig.patch.set_alpha(0.0)
    s = np.linspace(-3.6, 3.6, 400)
    ax.plot(s, 0.55 * np.sin(1.3 * s) + 0.12 * s ** 2, color="#9CC3E6", lw=2.2, alpha=0.9)
    for y, x in zip(Y, X):
        ax.plot([y[0], x[0]], [y[1], x[1]], color="#9CC3E6", lw=0.6, alpha=0.55)
    ax.scatter(Y[:, 0], Y[:, 1], s=9, color="#E8743B", lw=0, alpha=0.95, zorder=3)
    ax.scatter(X[:, 0], X[:, 1], s=7, color="#2BC08E", lw=0, alpha=0.95, zorder=4)
    ax.set_xlim(-3.5, 3.5)
    ax.set_ylim(-1.4, 2.5)
    ax.axis("off")
    fig.savefig(out, transparent=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
