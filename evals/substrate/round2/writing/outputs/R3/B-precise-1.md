No, not for prices you store, add up, or compare.

Binary floats cannot represent most decimal fractions exactly, so errors appear in ordinary arithmetic:

```python
>>> 0.1 + 0.2
0.30000000000000004
>>> 1.10 * 3
3.3000000000000003
```

A price like 1.10 is stored as the nearest binary fraction, which is slightly off. The error is tiny per operation, but it breaks equality checks (`total == 3.30` is false), accumulates over many additions, and can flip a rounding decision at the half-cent boundary, so invoices end up a cent off.

Use one of these instead:

- **Integer minor units**: store 1999 cents instead of 19.99. This is fast, exact, and works everywhere. The currency's minor unit varies (JPY has 0 decimals, KWD has 3), so store the currency alongside the amount.
- **Decimal type**: `Decimal` in Python, `BigDecimal` in Java, `decimal` in C#, `NUMERIC(p, s)` in SQL. These are exact for decimal fractions and let you control rounding explicitly. Construct them from strings (`Decimal("19.99")`), since `Decimal(19.99)` inherits the float's error.

JavaScript has no built-in decimal type, so there the usual choice is integer cents or a library such as decimal.js or dinero.js.

Floats are acceptable where exactness doesn't matter: statistical analysis, charts, or estimates that are never reconciled against real money.