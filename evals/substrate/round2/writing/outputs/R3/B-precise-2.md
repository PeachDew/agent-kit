No, not for money you add, compare, or store. Binary floats can't represent most decimal fractions exactly, so errors appear in ordinary arithmetic:

```
0.1 + 0.2        → 0.30000000000000004
1.10 * 3         → 3.3000000000000003
0.1 + 0.2 == 0.3 → false
```

A float stores a value as a sum of powers of two, and 0.10 has no finite expansion in base 2 (like 1/3 in decimal), so what gets stored is the nearest representable neighbour. Each operation rounds again, and the errors accumulate across sums, so totals drift by a cent, equality checks fail, and rounding at a .5 boundary goes the wrong way (in most languages 1.005 rounds to 1.00, because the stored value is 1.00499999999999989…).

Use one of these instead:

- **Integer minor units**: store 1999 cents, not 19.99. This is fast, exact, and works everywhere. Keep the currency alongside the amount, because not every currency has 2 decimal places (JPY has 0, KWD has 3).
- **Decimal type**: `Decimal` in Python, `BigDecimal` in Java, `decimal` in C#, `NUMERIC`/`DECIMAL` in SQL. This is better when you need fractional cents, such as unit prices, tax rates, or FX. Construct from strings (`Decimal("19.99")`), not from floats, or you import the error.

Either way, decide explicitly where rounding happens (per line item or on the total) and with which rule, since that is a business or legal decision.

Floats are acceptable where the cent doesn't matter: analytics, charts, estimates, statistical models. They are not acceptable for anything that gets charged, invoiced, reconciled, or compared for equality.