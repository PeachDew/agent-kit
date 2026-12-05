No, not for money you add, multiply, or compare. Binary floats can't represent most decimal fractions exactly, so errors appear in ordinary arithmetic:

```
0.1 + 0.2        → 0.30000000000000004
0.1 + 0.2 == 0.3 → false
1.15 * 100       → 114.99999999999999
```

A price like 0.10 is stored as the nearest binary fraction, which is slightly off. One operation rarely shows it, but sums over many rows drift, equality checks fail, and rounding can go the wrong way, so a total can end up a cent off.

Use one of these instead:

- **Integer minor units**: store 1999 cents instead of 19.99. This is fast, exact, and works everywhere. Keep in mind that currencies differ in decimal places (JPY has 0, KWD has 3), so store the currency alongside the amount.
- **Decimal type**: `Decimal` in Python, `BigDecimal` in Java, `decimal` in C#, `NUMERIC(p, s)` in SQL. These are exact for decimal fractions and are the better fit when you need sub-cent precision such as tax rates, unit prices like $0.00034, or FX.

Either way, decide explicitly where rounding happens (per line item or on the total) and which rounding mode you use, since exact types don't make that choice for you.

Floats are acceptable where exactness doesn't matter, such as charts, estimates, and statistical models. They are the wrong choice for anything that gets charged, invoiced, or reconciled.

JavaScript has only floating-point `number`, so there you would use integer cents (or `BigInt`) or a decimal library.