No. Binary floating point cannot represent most decimal fractions exactly, so errors appear in arithmetic and comparisons:

```python
>>> 0.1 + 0.2
0.30000000000000004
>>> 1.10 * 3
3.3000000000000003
```

These errors accumulate across sums, break equality checks, and cause off-by-a-cent results when rounding (for example, `round(2.675, 2)` gives `2.67` because the stored value is slightly below 2.675).

Use one of these instead:

- **Integer minor units**: store cents as an integer (`1999` for $19.99). It is fast, exact, and works in every language and database. You need to track the currency's exponent, since not all currencies have 2 decimal places (JPY has 0, KWD has 3). In JavaScript, a plain `number` is exact for integers only up to 2^53, so use `BigInt` beyond that.
- **Decimal type**: `decimal.Decimal` in Python, `BigDecimal` in Java, `decimal` in C#, `NUMERIC`/`DECIMAL` in SQL. This is better when you need fractional cents (unit prices, tax rates, FX rates) or explicit rounding modes. Construct from strings, not floats: `Decimal("19.99")`, not `Decimal(19.99)`.

Whichever you choose, decide the rounding rule explicitly (half-up vs. half-even, and at which step), since tax and accounting rules often dictate it.

Floats are acceptable where exactness is not required: approximate analytics, charting, or statistical models over prices. They are not acceptable for anything that gets charged, stored as a ledger value, or compared for equality.