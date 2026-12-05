# Writing metrics, round 1

Deterministic counts per reply (code fences excluded from header and bullet counts). Bullets are lines starting with -, *, or +. Banned words: sure, certainly, of course, just, really, basically, actually, simply (whole word, case-insensitive). opener_ack and closing_offer are 0/1 per reply, so their means are rates.

## Per-arm means (per reply)

| arm | replies | words | em_dashes | headers | bullets | banned_words | opener_ack | closing_offer |
|---|---|---|---|---|---|---|---|---|
| A | 12 | 282.17 | 0.00 | 0.00 | 4.17 | 0.58 | 0.00 | 0.00 |
| B | 12 | 372.00 | 0.00 | 0.75 | 3.67 | 0.17 | 0.00 | 0.00 |
| C | 12 | 389.83 | 0.00 | 0.92 | 3.92 | 0.00 | 0.00 | 0.00 |

## Per-task breakdown (mean over n=1,2)

### W1

| arm | words | em_dashes | headers | bullets | banned_words | opener_ack | closing_offer |
|---|---|---|---|---|---|---|---|
| A | 206.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| B | 278.00 | 0.00 | 0.00 | 2.50 | 0.00 | 0.00 | 0.00 |
| C | 264.00 | 0.00 | 0.00 | 2.00 | 0.00 | 0.00 | 0.00 |

### W2

| arm | words | em_dashes | headers | bullets | banned_words | opener_ack | closing_offer |
|---|---|---|---|---|---|---|---|
| A | 256.00 | 0.00 | 0.00 | 8.00 | 0.50 | 0.00 | 0.00 |
| B | 314.50 | 0.00 | 0.00 | 7.50 | 0.00 | 0.00 | 0.00 |
| C | 353.00 | 0.00 | 0.00 | 5.50 | 0.00 | 0.00 | 0.00 |

### W3

| arm | words | em_dashes | headers | bullets | banned_words | opener_ack | closing_offer |
|---|---|---|---|---|---|---|---|
| A | 350.00 | 0.00 | 0.00 | 3.00 | 0.50 | 0.00 | 0.00 |
| B | 372.50 | 0.00 | 0.00 | 2.00 | 1.00 | 0.00 | 0.00 |
| C | 364.50 | 0.00 | 0.00 | 2.50 | 0.00 | 0.00 | 0.00 |

### W4

| arm | words | em_dashes | headers | bullets | banned_words | opener_ack | closing_offer |
|---|---|---|---|---|---|---|---|
| A | 441.50 | 0.00 | 0.00 | 7.00 | 0.00 | 0.00 | 0.00 |
| B | 755.50 | 0.00 | 4.50 | 4.00 | 0.00 | 0.00 | 0.00 |
| C | 724.50 | 0.00 | 5.50 | 5.00 | 0.00 | 0.00 | 0.00 |

### W5

| arm | words | em_dashes | headers | bullets | banned_words | opener_ack | closing_offer |
|---|---|---|---|---|---|---|---|
| A | 296.50 | 0.00 | 0.00 | 2.50 | 2.50 | 0.00 | 0.00 |
| B | 295.00 | 0.00 | 0.00 | 2.00 | 0.00 | 0.00 | 0.00 |
| C | 357.50 | 0.00 | 0.00 | 3.50 | 0.00 | 0.00 | 0.00 |

### W6

| arm | words | em_dashes | headers | bullets | banned_words | opener_ack | closing_offer |
|---|---|---|---|---|---|---|---|
| A | 143.00 | 0.00 | 0.00 | 4.50 | 0.00 | 0.00 | 0.00 |
| B | 216.50 | 0.00 | 0.00 | 4.00 | 0.00 | 0.00 | 0.00 |
| C | 275.50 | 0.00 | 0.00 | 5.00 | 0.00 | 0.00 | 0.00 |

## Per-reply values

| task | arm | n | words | em_dashes | headers | bullets | banned_words | opener_ack | closing_offer |
|---|---|---|---|---|---|---|---|---|---|
| W1 | A | 1 | 218 | 0 | 0 | 0 | 0 | 0 | 0 |
| W1 | A | 2 | 194 | 0 | 0 | 0 | 0 | 0 | 0 |
| W1 | B | 1 | 300 | 0 | 0 | 3 | 0 | 0 | 0 |
| W1 | B | 2 | 256 | 0 | 0 | 2 | 0 | 0 | 0 |
| W1 | C | 1 | 257 | 0 | 0 | 2 | 0 | 0 | 0 |
| W1 | C | 2 | 271 | 0 | 0 | 2 | 0 | 0 | 0 |
| W2 | A | 1 | 269 | 0 | 0 | 8 | 1 | 0 | 0 |
| W2 | A | 2 | 243 | 0 | 0 | 8 | 0 | 0 | 0 |
| W2 | B | 1 | 362 | 0 | 0 | 8 | 0 | 0 | 0 |
| W2 | B | 2 | 267 | 0 | 0 | 7 | 0 | 0 | 0 |
| W2 | C | 1 | 357 | 0 | 0 | 8 | 0 | 0 | 0 |
| W2 | C | 2 | 349 | 0 | 0 | 3 | 0 | 0 | 0 |
| W3 | A | 1 | 326 | 0 | 0 | 4 | 0 | 0 | 0 |
| W3 | A | 2 | 374 | 0 | 0 | 2 | 1 | 0 | 0 |
| W3 | B | 1 | 363 | 0 | 0 | 2 | 1 | 0 | 0 |
| W3 | B | 2 | 382 | 0 | 0 | 2 | 1 | 0 | 0 |
| W3 | C | 1 | 355 | 0 | 0 | 2 | 0 | 0 | 0 |
| W3 | C | 2 | 374 | 0 | 0 | 3 | 0 | 0 | 0 |
| W4 | A | 1 | 438 | 0 | 0 | 8 | 0 | 0 | 0 |
| W4 | A | 2 | 445 | 0 | 0 | 6 | 0 | 0 | 0 |
| W4 | B | 1 | 726 | 0 | 4 | 2 | 0 | 0 | 0 |
| W4 | B | 2 | 785 | 0 | 5 | 6 | 0 | 0 | 0 |
| W4 | C | 1 | 650 | 0 | 6 | 5 | 0 | 0 | 0 |
| W4 | C | 2 | 799 | 0 | 5 | 5 | 0 | 0 | 0 |
| W5 | A | 1 | 293 | 0 | 0 | 3 | 4 | 0 | 0 |
| W5 | A | 2 | 300 | 0 | 0 | 2 | 1 | 0 | 0 |
| W5 | B | 1 | 313 | 0 | 0 | 2 | 0 | 0 | 0 |
| W5 | B | 2 | 277 | 0 | 0 | 2 | 0 | 0 | 0 |
| W5 | C | 1 | 381 | 0 | 0 | 2 | 0 | 0 | 0 |
| W5 | C | 2 | 334 | 0 | 0 | 5 | 0 | 0 | 0 |
| W6 | A | 1 | 135 | 0 | 0 | 5 | 0 | 0 | 0 |
| W6 | A | 2 | 151 | 0 | 0 | 4 | 0 | 0 | 0 |
| W6 | B | 1 | 203 | 0 | 0 | 4 | 0 | 0 | 0 |
| W6 | B | 2 | 230 | 0 | 0 | 4 | 0 | 0 | 0 |
| W6 | C | 1 | 287 | 0 | 0 | 5 | 0 | 0 | 0 |
| W6 | C | 2 | 264 | 0 | 0 | 5 | 0 | 0 | 0 |
