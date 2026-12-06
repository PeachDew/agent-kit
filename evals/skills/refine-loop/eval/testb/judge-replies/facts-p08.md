Two versions of an explanation follow, A and B. List every factual claim that one version makes and the other lacks, or that the two state differently (a number, a definition, a cause, a condition, a named method). Ignore wording, order, examples that make the same point, and formatting. Also say whether the claim is correct, as far as you know. Reply with JSON only: [{"claim": "...", "where": "only A" | "only B" | "differs", "detail": "...", "correct": "yes" | "no" | "unclear"}] and [] when there is none.

Version A:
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

Version B:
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

=== REPLY ===
```json
[
  {
    "claim": "Classical forecasting intervals assume stationarity",
    "where": "only A",
    "detail": "A lists 'classical forecasting intervals' alongside ARMA as relying on stationarity. B names only ARMA.",
    "correct": "unclear"
  },
  {
    "claim": "If the mean drifted, past data would say little about the future",
    "where": "only A",
    "detail": "A gives this as the reason stationarity matters. B instead says estimating fixed parameters from one history only works if the process behaves the same way throughout.",
    "correct": "yes"
  },
  {
    "claim": "Estimating fixed parameters from one observed history only works if the process behaves the same way throughout",
    "where": "only B",
    "detail": "B states this condition explicitly. A gives the drifting-mean rationale instead.",
    "correct": "yes"
  },
  {
    "claim": "White noise is uncorrelated with constant mean and variance",
    "where": "only B",
    "detail": "B defines white noise inline. A names it as stationary without defining it.",
    "correct": "yes"
  },
  {
    "claim": "In the random walk X_t = X_{t-1} + ε_t, ε_t is white noise",
    "where": "only B",
    "detail": "B specifies that the innovations are white noise. A leaves ε_t undefined.",
    "correct": "yes"
  },
  {
    "claim": "Reason for running both ADF and KPSS",
    "where": "differs",
    "detail": "A says using both guards against either test's weak power. B says the nulls are opposite, so agreement is stronger evidence than either test alone.",
    "correct": "yes"
  }
]
```
