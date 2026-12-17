"""Figures in the visual identity of the toolbox series.

Colours: Pannon blue for structure and the Okabe--Ito palette for data, as in
the book (``book/cover/brand.tex``). Flowsheets are drawn with orthogonal lines
in the arrangement of the P&I figures of the book: process units are boxes,
streams are horizontal and vertical lines with arrows, and measured streams
carry an instrument bubble (``FI``) as in a piping and instrumentation diagram.
"""
from __future__ import annotations

import numpy as np

BRAND = "#285780"
INK = "#1F2A36"
GRAY = "#6B7785"
PAPER = "#F4F6F8"
PALETTE = {"blue": "#0072B2", "verm": "#D55E00", "green": "#009E73", "orange": "#E69F00",
           "purple": "#CC79A7", "sky": "#56B4E9", "yellow": "#F0E442", "gray": GRAY, "brand": BRAND, "ink": INK}
CYCLE = [PALETTE[c] for c in ("blue", "verm", "green", "orange", "purple", "sky", "gray")]
#: colours of the classification of variables (chapter 3)
CLASS_COLORS = {"redundant": PALETTE["green"], "nonredundant": PALETTE["orange"],
                "observable": PALETTE["blue"], "unobservable": PALETTE["verm"]}

__all__ = ["BRAND", "PALETTE", "CYCLE", "CLASS_COLORS", "use_style", "plot_network", "plot_reconciliation",
           "plot_ellipse"]


def use_style():
    """Matplotlib defaults used for every figure of the book and the gallery."""
    import matplotlib as mpl

    mpl.rcParams.update({
        "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
        "legend.fontsize": 8, "axes.prop_cycle": mpl.cycler(color=CYCLE), "axes.spines.top": False,
        "axes.spines.right": False, "axes.edgecolor": "#4B5563", "axes.grid": True, "grid.color": "#E5E7EB",
        "grid.linewidth": 0.6, "legend.frameon": False, "figure.dpi": 110, "savefig.dpi": 200,
        "figure.figsize": (6.0, 3.2), "lines.linewidth": 1.4, "axes.titleweight": "bold",
        "figure.constrained_layout.use": True, "pdf.fonttype": 42,
    })


# ----------------------------------------------------------------------------- flowsheets
def _route(net, s, stub=1.3):
    """Way points of stream ``s`` from its source to its destination (orthogonal)."""
    src, dst = net.streams[s]
    if net.routes and s in net.routes:
        return [tuple(map(float, p)) for p in net.routes[s]]
    L = net.layout
    if src == "ENV":
        x, y = L[dst]
        return [(x - stub, y), (x, y)]
    if dst == "ENV":
        x, y = L[src]
        return [(x, y), (x + stub, y)]
    (x0, y0), (x1, y1) = L[src], L[dst]
    if abs(y0 - y1) < 1e-9 or abs(x0 - x1) < 1e-9:
        return [(x0, y0), (x1, y1)]
    xm = (x0 + x1) / 2
    return [(x0, y0), (xm, y0), (xm, y1), (x1, y1)]


def _clip(p, q, w, h):
    """Move point ``q`` (centre of a box of width w and height h) to the box edge on segment p--q."""
    (px, py), (qx, qy) = p, q
    if abs(px - qx) > abs(py - qy):
        return (qx - np.sign(qx - px) * w / 2, qy)
    return (qx, qy - np.sign(qy - py) * h / 2)


def plot_network(net, values=None, ax=None, fmt="{:.1f}", measured=None, classes=None, highlight=(),
                 box=(0.95, 0.62), label_streams=True, units_label=None, fontsize=8):
    """Draw a :class:`~datareconciliation.network.FlowNetwork` as a flowsheet.

    Parameters
    ----------
    net : FlowNetwork
        Network with a ``layout`` (unit coordinates) and optional ``routes``.
    values : mapping, optional
        Value to print under the name of every stream.
    measured : iterable of str, optional
        Measured streams; each gets an ``FI`` instrument bubble.
    classes : mapping, optional
        ``stream -> class`` (``redundant``, ``nonredundant``, ``observable``,
        ``unobservable``); the stream is drawn in the colour of its class.
    highlight : iterable of str
        Streams drawn thick in vermilion (for example a stream with a gross error).

    Returns
    -------
    matplotlib.axes.Axes
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch

    if not net.layout:
        raise ValueError("the network has no layout; pass layout={unit: (x, y)} to FlowNetwork")
    ax = ax or plt.gca()
    w, h = box
    measured = set(measured or ())
    xs, ys = [], []
    for s in net.stream_names:
        pts = _route(net, s)
        src, dst = net.streams[s]
        if src != "ENV":
            pts[0] = _clip(pts[1], pts[0], w, h)
        if dst != "ENV":
            pts[-1] = _clip(pts[-2], pts[-1], w, h)
        col = INK
        lw = 1.2
        if classes is not None and s in classes:
            col = CLASS_COLORS.get(classes[s], INK)
            lw = 1.8
        if s in highlight:
            col, lw = PALETTE["verm"], 2.4
        P = np.array(pts)
        ax.plot(P[:-1, 0], P[:-1, 1], color=col, lw=lw, solid_capstyle="butt", zorder=2)
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.22", color=col, lw=lw,
                                    shrinkA=0, shrinkB=0), zorder=2)
        xs += list(P[:, 0])
        ys += list(P[:, 1])
        # label on the longest segment
        seg = np.argmax([abs(P[i + 1] - P[i]).sum() for i in range(len(P) - 1)])
        (ax_, ay_), (bx_, by_) = P[seg], P[seg + 1]
        mx, my = (ax_ + bx_) / 2, (ay_ + by_) / 2
        horizontal = abs(by_ - ay_) < 1e-9
        if s in measured:
            if horizontal:
                cx, cy = mx, my + 0.38
                ax.plot([mx, mx], [my, cy - 0.16], color=GRAY, lw=0.8, zorder=1)
            else:
                cx, cy = mx - 0.42, my
                ax.plot([mx, cx + 0.16], [my, my], color=GRAY, lw=0.8, zorder=1)
            ax.add_patch(Circle((cx, cy), 0.16, fc="white", ec=BRAND, lw=1.0, zorder=4))
            ax.text(cx, cy, "FI", ha="center", va="center", fontsize=fontsize - 2.5, color=BRAND, zorder=5)
        if label_streams:
            lab = s if values is None else f"{s}\n{fmt.format(values[s])}"
            if horizontal:
                ax.text(mx, my - 0.1, lab, ha="center", va="top", fontsize=fontsize - 0.5, color=col, zorder=3,
                        linespacing=1.0)
            else:
                ax.text(mx + 0.1, my, lab, ha="left", va="center", fontsize=fontsize - 0.5, color=col, zorder=3,
                        linespacing=1.0)
    for u, (x, y) in net.layout.items():
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.06",
                                    fc=PAPER, ec=BRAND, lw=1.2, zorder=3))
        ax.text(x, y, (units_label or {}).get(u, u), ha="center", va="center", fontsize=fontsize, color=INK,
                fontweight="bold", zorder=4)
        xs += [x - w / 2, x + w / 2]
        ys += [y - h / 2, y + h / 2]
    ax.set_xlim(min(xs) - 0.4, max(xs) + 0.4)
    ax.set_ylim(min(ys) - 0.55, max(ys) + 0.55)
    ax.set_aspect("equal")
    ax.set_axis_off()
    return ax


# ----------------------------------------------------------------------------- results
def plot_reconciliation(res, ax=None, true=None):
    """Measured and reconciled values with one-sigma bars for every variable."""
    import matplotlib.pyplot as plt

    ax = ax or plt.gca()
    df = res.to_frame()
    xs = np.arange(len(df))
    ax.errorbar(xs - 0.13, df["measured"], yerr=df["sigma"], fmt="o", color=GRAY, ms=4,
                capsize=2, label="measured ± σ")
    ax.errorbar(xs + 0.13, df["reconciled"], yerr=df["sigma_hat"], fmt="s", color=PALETTE["blue"], ms=4,
                capsize=2, label="reconciled ± σ")
    if true is not None:
        ax.scatter(xs, np.asarray(true, float), marker="_", s=220, color=PALETTE["verm"], zorder=5, label="true")
    ax.set_xticks(xs, df.index, rotation=0)
    ax.legend(ncols=3, loc="upper left")
    return ax


def plot_ellipse(ax, mean, cov, k=2.0, **kw):
    """Draw the k-sigma ellipse of a two-dimensional Gaussian."""
    from matplotlib.patches import Ellipse

    vals, vecs = np.linalg.eigh(np.asarray(cov, float))
    ang = np.degrees(np.arctan2(vecs[1, 1], vecs[0, 1]))
    e = Ellipse(mean, 2 * k * np.sqrt(vals[1]), 2 * k * np.sqrt(vals[0]), angle=ang, **kw)
    ax.add_patch(e)
    return e
