# Stationarity in time series

A time series is **stationary** when its statistical properties do not change over time. Many models (such as ARMA) assume it, because they estimate fixed parameters from one observed history, which only works if the process behaves the same way throughout.

## Definitions

**Strict stationarity:** the joint distribution of (X_t, ..., X_{t+k}) equals that of (X_{t+h}, ..., X_{t+k+h}) for every shift h.

**Weak (covariance) stationarity**, the usual practical version, requires:

1. Constant mean: E[X_t] = μ.
2. Constant variance: Var(X_t) = σ².
3. Autocovariance that depends only on the lag h, not on t: Cov(X_t, X_{t+h}) = γ(h).

## Examples

- White noise (uncorrelated, constant mean and variance): stationary.
- Random walk, X_t = X_{t-1} + ε_t, where ε_t is white noise: not stationary. Its variance is tσ², growing with t.
- Linear trend plus noise: not stationary, because the mean changes. It is *trend-stationary*: subtracting the trend leaves a stationary series.

The random walk is *difference-stationary*: X_t − X_{t-1} = ε_t is stationary. The two cases need different fixes, detrending versus differencing. Using the wrong one can introduce spurious autocorrelation.

## Checking and fixing

- Plot the series with its rolling mean and variance, and inspect the autocorrelation function (ACF); slow decay suggests non-stationarity.
- Run the Augmented Dickey-Fuller test (null: unit root, so non-stationary) and the KPSS test (null: stationary). The nulls are opposite, so agreement is stronger evidence than either alone.
- Transform: difference, detrend, deseasonalize, or take logs to stabilize variance.
