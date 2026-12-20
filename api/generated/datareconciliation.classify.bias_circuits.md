> Minimal sets of measured variables whose bias signatures are dependent. The signature of a bias in measurement j is the column G e_j of the projected constraint matrix.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.classify.bias_circuits.html

# datareconciliation.classify.bias_circuits

datareconciliation.classify.bias_circuits(*A*, *measured=None*, *names=None*, *max_size=None*, *tol=1e-08*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/classify.html#bias_circuits)

Minimal sets of measured variables whose bias signatures are dependent.

The signature of a bias in measurement `j` is the column `Ge_j` of the projected constraint matrix. A *circuit* is a minimal set of columns that is linearly dependent; in a flow network it is a cycle of the process graph (Narasimhan and Jordache, 1999, Example 7-9). Biases on any `c-1` streams of a circuit of size `c` produce the same residuals as suitable biases on any other `c-1` of them, so they cannot be told apart.
