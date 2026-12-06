# Stationarity in time series

Suppose you fit a model to five years of monthly sales and use it to forecast next year. That works only if the process behind the data keeps behaving as it did. Stationarity is the formal version of that assumption.

A series is **strictly stationary** if shifting it in time leaves the joint distribution of any set of observations unchanged: (X₁, X₂, X₃) and (X₁₀₁, X₁₀₂, X₁₀₃) have the same distribution.

That is hard to check, so practice relies on **weak (covariance) stationarity**, which requires:

1. The mean is constant over time.
2. The variance is constant and finite.
3. The covariance between Xₜ and Xₜ₊ₖ depends only on the lag k, not on t.

Weak stationarity constrains only the mean and covariances, not the full distribution. For Gaussian series, which those fully determine, the two definitions coincide.

**Common violations:**

- *Trend*: the mean drifts up or down, as with GDP.
- *Seasonality*: the mean cycles with the calendar, as with December retail peaks.
- *Growing variance*: swings get larger as the level rises.
- *Unit root*: as in a random walk, Xₜ = Xₜ₋₁ + εₜ, whose variance grows with t.

**Fixes:** differencing (Xₜ − Xₜ₋₁) removes linear trends and unit roots; seasonal differencing removes seasonality; taking logs stabilizes growing variance.

**Tests:** the Augmented Dickey–Fuller (ADF) test takes a unit root as its null hypothesis; KPSS takes stationarity. Because the nulls are opposite, agreement between them is stronger evidence than either alone.
