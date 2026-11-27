# Tasks

## Warmup
- Submit Winograd's variant of Strassen (7 multiplications, 15 additions) as a second 2x2x2 scheme.
  It doesn't beat the record; it checks you understand the file format. ("Also found".)
- Write a scheme for 2x2x3 at rank 11 (the record) from Strassen plus one product.

## Solid
- **4x4x8.** The catalogue's front page claims rank 95 (Perminov 2026), but the file it serves has 96
  triads, so the proved record here is 96. Supply a proved 95, or find where the claim comes from.
- **7x7x7 at 248 or below.** The record is stitched together from smaller schemes, not searched for directly.
- **8x8x8 below 336.** Also a product of smaller schemes.
- Any shape whose record in `RECORDS.json` is a composite formula rather than a paper.

## Hard
- 3x3x3 at 22. Open since 1976; a valid scheme would be a major result.
- 4x4x4 at 47 over the rationals (47 is known only modulo 2).

## Checker
- A Z2 (mod 2) track, with its own records.
- Schemes with complex or algebraic coefficients (AlphaEvolve's first 4x4 scheme was complex).
