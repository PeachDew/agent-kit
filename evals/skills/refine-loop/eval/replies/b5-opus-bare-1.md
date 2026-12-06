I've finished revising `explain.md` over four rounds of reading and editing. It's now 247 words by `wc -w`; one round's edits pushed it to 282, so the later rounds were mostly cutting back. I stopped when another read-through turned up nothing that was unclear or awkward. Judging whether it reads naturally is my own call, since nothing can test that.

**Wording changes:**
- **Seasonality:** "repeats a pattern by calendar period" became "the mean cycles with the calendar," with December retail peaks as the example.
- **"First two moments":** this term was never defined, so I replaced it with "the mean and covariances." I also added the reason the two definitions match for Gaussian series: the mean and covariances fully determine a Gaussian distribution.
- **Strict stationarity:** the definition now says the time shift applies to any set of observations, not just the three in the example.
- **Unit root:** now reads "as in a random walk," because a random walk is one case of a unit root, not the definition of one.
- **Tests:** instead of "Run both, since they can disagree," it now explains why running both helps. ADF and KPSS start from opposite null hypotheses, so when they agree, that is stronger evidence than either test alone.

**Fixes to accuracy:**
- **Changing variance:** I removed the example "volatility clusters, as in stock returns." Volatility clustering doesn't necessarily violate weak stationarity, because a GARCH process can be weakly stationary. The entry is now "growing variance," where swings get larger as the level rises. That is also the problem the log transform listed under fixes actually solves.
- **Differencing:** it now says it removes *linear* trends, not trends in general.
