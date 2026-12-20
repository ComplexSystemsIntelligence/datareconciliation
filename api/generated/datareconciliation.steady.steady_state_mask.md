> True where all columns have an R statistic below r_crit. r_crit of about 2 is a common practical choice; with l1=0.2, l2=l3=0.1 Cao and Rhinehart report a critical value close to 2 at a roughly 5 % level for white noise.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.steady.steady_state_mask.html

# datareconciliation.steady.steady_state_mask

datareconciliation.steady.steady_state_mask(*data*, *r_crit=2.0*, *min_len=1*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/steady.html#steady_state_mask)

True where *all* columns have an R statistic below `r_crit`.

`r_crit` of about 2 is a common practical choice; with `l1=0.2,l2=l3=0.1` Cao and Rhinehart report a critical value close to 2 at a roughly 5 % level for white noise.
