> Variable importance in projection of a fitted sklearn.cross_decomposition.PLSRegression (one output). VIP_j^2 = p * sum_a (w_ja / |w_a|)^2 SS_a / sum_a SS_a, with SS_a the variance of y explained by component a.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.vip_scores.html

# datareconciliation.softsensors.vip_scores

datareconciliation.softsensors.vip_scores(*pls*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/features.html#vip_scores)

Variable importance in projection of a fitted [`sklearn.cross_decomposition.PLSRegression`](https://scikit-learn.org/stable/modules/generated/sklearn.cross_decomposition.PLSRegression.html#sklearn.cross_decomposition.PLSRegression) (one output).

VIP_j^2 = p * sum_a (w_ja / [|w_a|])^2 SS_a / sum_a SS_a, with SS_a the variance of y explained by component a. Inputs with VIP > 1 are usually considered important (Wold, Sjöström and Eriksson, 2001).
