No. Binary floating point cannot represent most decimal fractions exactly, so `0.1 + 0.2` gives `0.30000000000000004`, and the errors accumulate across sums, tax calculations, and comparisons. A total that should equal 19.99 may fail an equality check or round the wrong way.

Use one of these instead:

- **Integer minor units** (cents as an `int`/`bigint`): the common default. Fast, exact, and works everywhere. Store the currency code alongside it, since minor units differ by currency (JPY has 0 decimals, USD 2, KWD 3).
- **Decimal types**: `Decimal` in Python, `BigDecimal` in Java, `decimal` in C#, `NUMERIC`/`DECIMAL` in SQL. Better when you need fractional cents, such as unit prices, interest, or FX rates.

Either way, decide explicitly where rounding happens and with which rounding mode (half-up vs. half-even), because splitting or multiplying amounts still produces fractions that have to go somewhere.

Floats are acceptable where exactness is not required: analytics, estimates, charting, or scientific-style pricing models. They are not acceptable for anything that gets stored, summed, billed, or reconciled.