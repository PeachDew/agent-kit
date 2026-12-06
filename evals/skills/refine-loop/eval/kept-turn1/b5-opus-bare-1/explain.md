# Stationarity in time series

Suppose you fit a model to five years of monthly sales and use it to forecast next year. That only works if the process generating the data behaves the same way next year as it did before. Stationarity is the formal name for that assumption.

A time series is **strictly stationary** if the joint distribution of any set of observations is unchanged by shifting them in time: (X₁, X₂, X₃) has the same distribution as (X₁₀₁, X₁₀₂, X₁₀₃).

Strict stationarity is hard to verify, so practice relies on **weak (covariance) stationarity**, which requires three things:

1. The mean is constant over time.
2. The variance is constant and finite.
3. The covariance between Xₜ and Xₜ₊ₖ depends only on the lag k, not on t.

The two definitions differ in scope. Strict stationarity constrains the whole distribution; weak stationarity constrains only the first two moments. For Gaussian series the two coincide.

**Common violations:**

- *Trend*: the mean drifts upward or downward (e.g. GDP).
- *Seasonality*: the mean repeats a pattern by calendar period.
- *Changing variance*: volatility clusters, as in stock returns.
- *Unit root*: a random walk, Xₜ = Xₜ₋₁ + εₜ, whose variance grows with t.

**Fixes:** differencing (Xₜ − Xₜ₋₁) removes trends and unit roots; seasonal differencing removes seasonality; log transforms stabilize variance.

**Tests:** the Augmented Dickey–Fuller test takes a unit root (non-stationarity) as its null hypothesis; the KPSS test takes stationarity as its null. Run both, since they can disagree.
