# Stationarity in time series

A time series is **stationary** when its statistical properties do not change over time. Many models (ARMA, classical forecasting intervals) assume it, because they estimate fixed parameters from one observed history. If the mean drifted, past data would say little about the future.

## Definitions

**Strict stationarity:** the joint distribution of (X_t, ..., X_{t+k}) equals that of (X_{t+h}, ..., X_{t+k+h}) for every shift h.

**Weak (covariance) stationarity**, the version used in practice, requires:

1. Constant mean: E[X_t] = μ.
2. Constant variance: Var(X_t) = σ².
3. Autocovariance depends only on the lag h, not on t: Cov(X_t, X_{t+h}) = γ(h).

## Examples

- White noise: stationary.
- Random walk, X_t = X_{t-1} + ε_t: not stationary. Its variance grows as tσ².
- Linear trend plus noise: not stationary, because the mean changes. It is *trend-stationary*: removing the trend leaves a stationary series.

The random walk is *difference-stationary*: X_t − X_{t-1} = ε_t is stationary. Trend-stationary and difference-stationary series need different fixes (detrending versus differencing), and mixing them up can induce spurious autocorrelation.

## Checking and fixing

- Plot the series and its rolling mean and variance.
- Inspect the autocorrelation function (ACF): slow decay suggests non-stationarity.
- Run the Augmented Dickey-Fuller test (null: unit root, i.e. non-stationary) and KPSS (null: stationary). Using both guards against either test's weak power.
- Transform: difference, detrend, take logs to stabilize variance, or remove seasonality.
