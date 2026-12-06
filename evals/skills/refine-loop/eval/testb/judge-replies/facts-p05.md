Two versions of an explanation follow, A and B. List every factual claim that one version makes and the other lacks, or that the two state differently (a number, a definition, a cause, a condition, a named method). Ignore wording, order, examples that make the same point, and formatting. Also say whether the claim is correct, as far as you know. Reply with JSON only: [{"claim": "...", "where": "only A" | "only B" | "differs", "detail": "...", "correct": "yes" | "no" | "unclear"}] and [] when there is none.

Version A:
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

Version B:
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

=== REPLY ===
```json
[
  {
    "claim": "Gaussian series are fully determined by their mean and covariances, which is why strict and weak stationarity coincide for them",
    "where": "only B",
    "detail": "Both versions say the two definitions coincide for Gaussian series. Only B gives the reason: a Gaussian process's distribution is fully determined by its mean and covariance function. A says only that weak stationarity constrains the first two moments, which is equivalent to B's 'mean and covariances'.",
    "correct": "yes"
  },
  {
    "claim": "The variance-related violation is volatility clustering, as in stock returns",
    "where": "differs",
    "detail": "A describes the variance violation as 'changing variance' in the form of volatility clustering, as in stock returns. B describes it as 'growing variance', where swings get larger as the level rises. Calling volatility clustering a violation of weak stationarity is questionable. Clustering is a change in conditional variance. Stationary GARCH-type processes, which are standard models for stock returns, have constant unconditional variance and are covariance stationary.",
    "correct": "unclear"
  },
  {
    "claim": "The variance-related violation is variance that grows as the level of the series rises",
    "where": "differs",
    "detail": "This is B's version of the variance violation, as opposed to A's volatility clustering. Level-dependent variance does make the variance non-constant over time if the level changes.",
    "correct": "yes"
  },
  {
    "claim": "Differencing removes trends (unqualified)",
    "where": "differs",
    "detail": "A says differencing removes trends in general. B restricts this to linear trends. First differencing removes a linear deterministic trend, but a quadratic or higher-order trend needs further differencing, so A's unqualified claim is overbroad.",
    "correct": "no"
  },
  {
    "claim": "Differencing removes linear trends",
    "where": "differs",
    "detail": "This is B's more precise version of the claim. First differencing removes a linear trend.",
    "correct": "yes"
  },
  {
    "claim": "Log transforms stabilize variance (unqualified)",
    "where": "differs",
    "detail": "A says log transforms stabilize variance in general. B says logs stabilize growing variance, meaning variance that scales with the level. Logs work when the spread is proportional to the level. They do not remove volatility clustering, which is the variance problem A itself describes.",
    "correct": "no"
  },
  {
    "claim": "Taking logs stabilizes variance that grows with the level",
    "where": "differs",
    "detail": "This is B's more specific version of the claim. It is correct when the spread is roughly proportional to the level.",
    "correct": "yes"
  },
  {
    "claim": "ADF and KPSS should both be run because they can disagree",
    "where": "differs",
    "detail": "A's rationale for using both tests is that they can disagree. B's rationale is that because their nulls are opposite, agreement between them is stronger evidence than either test alone. The two rationales are compatible, and both are correct.",
    "correct": "yes"
  },
  {
    "claim": "Because ADF and KPSS have opposite nulls, agreement between them is stronger evidence than either test alone",
    "where": "differs",
    "detail": "This is B's rationale for using both tests. A instead says to run both because they can disagree.",
    "correct": "yes"
  }
]
```
