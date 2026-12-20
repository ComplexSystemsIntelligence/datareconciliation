"""
From flowsheet to equations: the incidence matrix
=================================================

A flowsheet is a directed graph: the process units are its nodes, the streams
its edges, and one extra node, the environment, is the source of every feed and
the sink of every product. The total mass balance of a unit at steady state says
that what enters leaves. Written for every unit, these balances form the linear
system ``B x = 0`` whose matrix is the incidence matrix of the graph without the
environment row: ``+1`` where a stream enters a unit, ``-1`` where it leaves.

The example builds the teaching plant of the book (mixer M1, reactor R1,
separator S1, splitter SP1; streams F1--F7), prints its incidence matrix and its
degrees of freedom, and draws the flowsheet.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import plot_network, use_style

use_style()

# [snippet:incidence]
net, x_true = teaching_plant()
B = net.incidence()
print(
    pd.DataFrame(B, index=net.unit_names, columns=net.stream_names).astype(
        int
    )
)
print(
    "rank:",
    np.linalg.matrix_rank(B),
    " degrees of freedom:",
    net.n_streams - np.linalg.matrix_rank(B),
)
print("true flows close every balance:", np.allclose(B @ x_true, 0))
# [/snippet:incidence]

# %%
# Four independent balances and seven flows leave three degrees of freedom:
# three flows, chosen well, determine all the others. The sum of the four rows
# is the overall balance of the plant (fresh feed = product + purge), the
# balance of the environment node with the opposite sign; it is not an extra
# equation.

fig, ax = plt.subplots(figsize=(6.4, 3.0))
plot_network(net, values=x_true, fmt="{:.0f} kg/h", ax=ax)
