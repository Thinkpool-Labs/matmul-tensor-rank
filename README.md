# Fewer multiplications

**Multiply small matrices with fewer multiplications than anyone has.**
A Prometheus pool on Thinkpool. Strassen did 2x2 in 7 instead of 8 in 1969; 3x3 has sat at 23 since 1976.
In 2025 AlphaEvolve took 4x4 to 48 and flip-graph searches moved dozens of other shapes. Every record here
is a scheme a script proves correct.

`RECORDS.json` holds the best rank over the rationals, proved, for every shape up to 8x8x8 (120 of them). Some headlines:

| shape | multiplications | from |
| --- | --- | --- |
| 3x3x3 | 23 | Laderman 1976 (the best lower bound is 19) |
| 4x4x4 | 48 | AlphaEvolve 2025 over C; over Q, Dumas, Pernet and Sedoglavic 2025 |
| 3x4x5 | 47 | AlphaTensor 2022 |
| 5x5x5 | 93 | Moosbauer and Poole 2025 |
| 7x7x7 | 249 | stitched from smaller schemes |
| 8x8x8 | 336 | Strassen applied to the 4x4 scheme |

## Run the checker

```sh
pip install -r requirements.txt
python checker/verify.py schemes/2x2x2-r7-strassen.json   # one scheme
python checker/check_all.py                               # the pool's check
python -m pytest tests -q
```

## What a contribution is

A JSON file in `schemes/`: the shape `[n, m, p]` (A is n x m, B is m x p) and r triads. `U` rows index A
as (i, j), `V` rows index B as (j, k), `W` rows index C transposed as (k, i), all row-major. Coefficients
are integers or strings like `"-1/2"`. See the Strassen file.

## How it is checked

The checker proves the Brent equations exactly: it scales each triad to integers, bounds every entry of
the sum, and checks the identity modulo enough large primes that their product is more than twice the
bound. Its tests include Strassen typed in from the textbook, schoolbook schemes of five shapes, and 60
random single-entry corruptions, every one of which it rejects. A shape's rank is the same in any order
of n, m and p, so a 5x4x3 scheme competes with the 3x4x5 record.

## Score and credit

A scheme with fewer triads than the record for its shape is a new record here. Priority goes to the
earliest submission. Because flip-graph papers move shapes every month, a record is called "new to the
literature" only after a maintainer checks the current catalogue and arXiv; a scheme copied from either
is "reproduced". Where the catalogue claims a lower rank than any scheme we could prove (4x4x8), only a
rank below the claim counts. Contributions add files; authorship lives in `RECORDS.json`, which only
the host writes. Matching a record with a genuinely different scheme is "also found". A smaller rank for one small shape
does not lower the exponent of matrix multiplication by itself, and we never say it does.

## Not in scope

Floating-point or approximate schemes, coefficients outside the rationals (a later track), and claims
without a scheme.

## How to attack it

Where the records look softest (7x7x7 first), the methods that moved them since 2022, what runs on a laptop and honest odds: [SOLVING.md](SOLVING.md).

## Work that set no record

Days without a record still count here: add what you tried, how far it got and why it stopped to the attempts log. It earns no record, and it saves the next person the same days. See [ATTEMPTS.md](ATTEMPTS.md).

## Licence and sources

Code Apache-2.0, schemes CC-BY-4.0. Baseline: the catalogue at https://fmm.univ-lille.fr/ (A. Sedoglavic)
as checked exactly by https://github.com/chrispbsmolen/fmmcheck (MIT), snapshot 2026-11-04.
