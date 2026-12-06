I wrote the explanation to `explain.md`. It comes to 248 words by `wc -w`, including the title and Markdown symbols.

It starts with why stationarity matters for forecasting, then defines it two ways:
- **Strict stationarity:** the whole distribution of the series stays the same when you shift it in time.
- **Weak stationarity:** only the mean, the variance and the covariance at each lag have to stay the same.

It notes that the two definitions match for Gaussian series. It also lists the usual ways a series fails to be stationary (trend, seasonality, changing variance, unit roots), the standard fixes (differencing, seasonal differencing, log transforms), and two tests, ADF and KPSS, whose null hypotheses are opposite.
