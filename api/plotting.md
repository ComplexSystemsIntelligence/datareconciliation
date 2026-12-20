> Figures in the visual identity of the toolbox series. Colours: Pannon blue for structure and the Okabe–Ito palette for data, as in the book (book/cover/brand.tex).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/plotting.html

# Figures

Figures in the visual identity of the toolbox series.

Colours: Pannon blue for structure and the Okabe–Ito palette for data, as in the book (`book/cover/brand.tex`). Flowsheets are drawn with orthogonal lines in the arrangement of the P&I figures of the book: process units are boxes, streams are horizontal and vertical lines with arrows, and measured streams carry an instrument bubble (`FI`) as in a piping and instrumentation diagram.

Flowsheets with orthogonal lines and reconciliation plots.

## Functions

| [`use_style`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)() | Matplotlib defaults used for every figure of the book and the gallery. |
|---|---|
| [`plot_network`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_network.html#datareconciliation.plotting.plot_network)(net[, values, ax, fmt, ...]) | Draw a [`FlowNetwork`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.network.FlowNetwork.html#datareconciliation.network.FlowNetwork) as a flowsheet. |
| [`plot_reconciliation`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_reconciliation.html#datareconciliation.plotting.plot_reconciliation)(res[, ax, true]) | Measured and reconciled values with one-sigma bars for every variable. |
| [`plot_ellipse`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_ellipse.html#datareconciliation.plotting.plot_ellipse)(ax, mean, cov[, k]) | Draw the k-sigma ellipse of a two-dimensional Gaussian. |

## Constants

| [`BRAND`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.BRAND.html#datareconciliation.plotting.BRAND) | str(object='') -> str str(bytes_or_buffer[, encoding[, errors]]) -> str |
|---|---|
| [`PALETTE`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE) |  |
| [`CYCLE`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.CYCLE.html#datareconciliation.plotting.CYCLE) | Built-in mutable sequence. |
| [`CLASS_COLORS`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.CLASS_COLORS.html#datareconciliation.plotting.CLASS_COLORS) | colours of the classification of variables (chapter 3) |
