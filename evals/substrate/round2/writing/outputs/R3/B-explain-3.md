No. Binary floating point cannot represent most decimal fractions exactly, so errors appear in arithmetic and comparisons: in IEEE 754 doubles, `0.1 + 0.2` equals `0.30000000000000004`, not `0.3`. Across sums, tax calculations, and equality checks, those errors produce totals that are off by a cent and reconciliations that fail.

Use one of these instead:

- **Integer minor units** (cents as an `int`/`bigint`): fast, exact, and the common choice for storage and APIs. Stripe does this. Keep the currency code alongside the amount, since minor units differ per currency (JPY has 0 decimal places, BHD has 3).
- **Decimal types** (`decimal.Decimal` in Python, `BigDecimal` in Java, `decimal` in C#, `NUMERIC`/`DECIMAL` in SQL): exact base-10 arithmetic with explicit rounding control. Better when you need fractional cents, such as unit prices, tax rates, or FX conversion.

Whichever you choose, decide the rounding rule (half-up vs. half-even) and the point where rounding happens, because that is the other place cent discrepancies come from.

Floats are acceptable where the value is an approximation anyway and never reconciled against a ledger: analytics, charting, price forecasts, statistical models.