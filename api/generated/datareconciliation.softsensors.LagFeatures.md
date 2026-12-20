> scikit-learn transformer producing lagged inputs. Rows are kept: the first max lag rows are filled with the earliest available value (an online sensor starts with a flat history). Use it in a pipeline on data in time order.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.LagFeatures.html

# datareconciliation.softsensors.LagFeatures

classdatareconciliation.softsensors.LagFeatures(*lags=3*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/features.html#LagFeatures)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator), [`TransformerMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.TransformerMixin.html#sklearn.base.TransformerMixin)

scikit-learn transformer producing lagged inputs.

Rows are kept: the first `maxlag` rows are filled with the earliest available value (an online sensor starts with a flat history). Use it in a pipeline on data in time order.
