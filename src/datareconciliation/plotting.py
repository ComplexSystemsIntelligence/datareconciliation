"""Plotting helpers in the visual identity of the book (University of Pannonia palette)."""
from __future__ import annotations

import numpy as np

PALETTE = {"blue": "#285780", "dark": "#1B3A57", "mid": "#4F7FAD", "light": "#A9C4DE", "pale": "#E6EEF6",
           "orange": "#E07B39", "green": "#3E8E63", "red": "#B83A3A", "purple": "#7A5C99", "yellow": "#D9A520",
           "grey": "#6B7280"}
CYCLE = [PALETTE[c] for c in ("blue", "orange", "green", "purple", "red", "mid", "yellow", "grey")]

__all__ = ["PALETTE", "CYCLE", "use_style", "plot_network", "plot_reconciliation"]


def use_style():
    """Matplotlib defaults used for every figure of the book."""
    import matplotlib as mpl
    from matplotlib import font_manager

    fams = {f.name for f in font_manager.fontManager.ttflist}
    family = "IBM Plex Sans" if "IBM Plex Sans" in fams else "DejaVu Sans"
    mpl.rcParams.update({
        "font.family": family, "font.size": 9.5, "axes.titlesize": 10, "axes.labelsize": 9.5,
        "axes.prop_cycle": mpl.cycler(color=CYCLE), "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#4B5563", "axes.grid": True, "grid.color": "#E5E7EB", "grid.linewidth": 0.6,
        "legend.frameon": False, "figure.dpi": 110, "savefig.dpi": 200, "figure.figsize": (6.4, 3.4),
        "lines.linewidth": 1.4, "axes.titleweight": "semibold", "figure.constrained_layout.use": True,
    })


def plot_network(net, values=None, ax=None, fmt="{:.1f}", highlight=(), pos=None, node_size=1100):
    """Draw a :class:`~datareconciliation.network.FlowNetwork` with stream labels.

    The plant boundary is drawn as separate small grey nodes per stream so that
    feeds and products do not clutter the picture.
    """
    import matplotlib.pyplot as plt
    import networkx as nx

    ax = ax or plt.gca()
    g = nx.DiGraph()
    g.add_nodes_from(net.unit_names)
    edges = []
    for s, (a, b) in net.streams.items():
        a2 = f"in_{s}" if a == "ENV" else a
        b2 = f"out_{s}" if b == "ENV" else b
        g.add_edge(a2, b2)
        edges.append((a2, b2, s))
    if pos is None:
        try:
            pos = nx.nx_agraph.graphviz_layout(g, prog="dot", args="-Grankdir=LR")
        except Exception:
            # layer = shortest distance from any feed, which keeps recycles readable
            starts = [n for n in g.nodes if n.startswith("in_")] or list(g.nodes)[:1]
            dist = {}
            for st in starts:
                for n, d in nx.single_source_shortest_path_length(g, st).items():
                    dist[n] = min(d, dist.get(n, d))
            for n in g.nodes:
                g.nodes[n]["layer"] = dist.get(n, 0)
            pos = nx.multipartite_layout(g, subset_key="layer")
    units = [n for n in g.nodes if n in net.unit_names]
    ends = [n for n in g.nodes if n not in net.unit_names]
    nx.draw_networkx_nodes(g, pos, nodelist=units, node_color=PALETTE["pale"], edgecolors=PALETTE["blue"],
                           node_size=node_size, ax=ax, linewidths=1.2)
    nx.draw_networkx_nodes(g, pos, nodelist=ends, node_color="#D1D5DB", node_size=60, ax=ax)
    nx.draw_networkx_labels(g, pos, labels={u: u for u in units}, font_size=9, font_color=PALETTE["dark"], ax=ax)
    for a, b, s in edges:
        col = PALETTE["orange"] if s in highlight else PALETTE["dark"]
        nx.draw_networkx_edges(g, pos, edgelist=[(a, b)], ax=ax, edge_color=col, arrows=True, arrowsize=12,
                               node_size=node_size if b in units else 60, width=1.6 if s in highlight else 1.1)
        xm, ym = (np.array(pos[a]) + np.array(pos[b])) / 2
        lab = s if values is None else f"{s}\n{fmt.format(values[s])}"
        ax.text(xm, ym, lab, fontsize=7.5, ha="center", va="center", color=col,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
    ax.set_axis_off()
    return ax


def plot_reconciliation(res, ax=None, true=None):
    """Measured and reconciled values with one-sigma bars for every variable."""
    import matplotlib.pyplot as plt

    ax = ax or plt.gca()
    df = res.to_frame()
    xs = np.arange(len(df))
    ax.errorbar(xs - 0.12, df["measured"], yerr=df["sigma"], fmt="o", color=PALETTE["grey"], ms=4,
                capsize=2, label="measured ± σ")
    ax.errorbar(xs + 0.12, df["reconciled"], yerr=df["sigma_hat"], fmt="s", color=PALETTE["blue"], ms=4,
                capsize=2, label="reconciled ± σ")
    if true is not None:
        ax.scatter(xs, np.asarray(true, float), marker="_", s=220, color=PALETTE["orange"], zorder=5, label="true")
    ax.set_xticks(xs, df.index, rotation=0)
    ax.legend(ncols=3, loc="upper left", fontsize=8)
    return ax
