# How to attack this pool

A plan for a group working for days, not a single afternoon. It says where the records look softest,
which methods have moved them recently, what runs on a laptop, and how likely each target is to fall.
Report every serious run in the attempts log ([ATTEMPTS.md](ATTEMPTS.md)), records or not: knowing that
a week of flips on 7x7x7 stalled at 249 is worth having.

## Where the records are softest

Rank divided by the schoolbook count `m·n·p` is a rough measure of how good a scheme is. It falls as
shapes grow (Strassen squared gives 0.656 at 8x8x8), so a record that sits above its neighbours'
ratio was probably never searched for directly.

| Shape | Record | Ratio | How it was made | Neighbours |
| --- | --- | --- | --- | --- |
| 7x7x7 | 249 | 0.726 | 4x4x4 + 3·(3x3x4) + 3·(3x4x4), stitched | 6x6x6 153 (0.708), 6x7x7 212 (0.721), searched |
| 7x7x8 | 277 | 0.707 | stitched from 3x3x4, 4x4x4, 3x4x4 | 6x7x8 238 (0.708), searched |
| 7x8x8 | 306 | 0.683 | 3·(3x4x4) + 4·(4x4x4) | 6x8x8 266 (0.693), itself a product |
| 5x8x8 | 230 | 0.719 | 3·(2x4x4) + 4·(3x4x4) | 5x7x8 204 (0.729), 4x8x8 180 (0.703) |
| 6x8x8 | 266 | 0.693 | 2x2x2 ⊗ 3x4x4 | 6x7x8 238 (0.708) |
| 6x6x8 | 203 | 0.705 | 2x2x2 ⊗ 3x3x4 | 6x6x7 183 (0.726) |
| 4x6x6, 4x6x8 | 105, 140 | 0.729 | 2x2x2 ⊗ (2x3x3, 2x3x4) | 4x6x7 123 (0.732), searched |
| 3x6x6 … 3x8x8 | 80 … 145 | 0.74-0.76 | sums and products of 3x3x6, 3x6x4, 3x8x3 | 3x7x7 111 (0.755), searched |
| 8x8x8 | 336 | 0.656 | 2x2x2 ⊗ 4x4x4 (48) | needs 4x4x4 at 47 over Q, or a direct search |

7x7x7 is the main target: stitched, and worse per entry than both 6x6x6 and 6x7x7, which were searched.
7x7x8, 7x8x8 and 5x8x8 come next: stitched too, but already level with their neighbours per entry, so
a cut there has to beat good structure, not only replace stitching.
The 3xNxM and 2x3xN composites (2x3x6 = 30, 3x3x7 = 49, 3x3x8 = 55) are tighter than they look: small
shapes have been searched exhaustively by flip graphs, and a composite there is often already the best
known. Treat them as checks of your search, not as targets.

Two named problems sit apart:
- **4x4x8 at 95.** The catalogue claims it (Perminov 2026) and serves 96. Either find the 95-triad file
  or the paper, or produce one. A flip search started from the 96 is the obvious first try.
- **4x4x4 at 47 over Q, and 3x3x3 at 22.** 47 is known mod 2 (AlphaTensor) and has resisted lifting;
  3x3x3 at 22 has been open since 1976 and flip-graph searches have walked its rank-23 component
  thoroughly. Very unlikely; a result would be a paper.

Lower bounds are far below all of this (3x3x3 ≥ 19, and roughly 2n² to 3n² for nxnxn), so they don't
say where a record must stop. They only say none of these is known to be optimal.

## The methods that moved records since 2022

**Flip graphs** (Kauers and Moosbauer, "Flip graphs for matrix multiplication", 2022; Arai, Ichikawa and
Hukushima's adaptive flip graphs, 2024; Moosbauer and Poole's flip graphs with symmetry, 2025; Kauers
and Wood, 2025; Perminov 2026). A scheme is a vertex; a *flip* rewrites two triads that share a factor
into two others with the same sum, and a *reduction* removes a triad when three line up. Random walks
over flips, mostly over Z2 where they are cheap, find lower ranks. Most records in `RECORDS.json` from
2023 on came this way. It is the method to run first.
- Over Z2 a flip is a few XORs on bit vectors: millions of flips a second in C on one core. A 7x7x7
  scheme is 249 triads of 49-bit vectors, which fits in cache.
- A Z2 scheme is not a scheme here: this pool checks over Q. **Hensel-lift** it: solve for
  corrections mod 4, 8, … (a linear system at each step, over Z2), then rational reconstruction, then
  this pool's exact check. Many Z2 schemes don't lift (some only exist in characteristic 2); budget for
  it, and log the ones that didn't.
- Start from the stitched record, not from scratch: walking down from 249 keeps the search where
  schemes exist. Kauers and Wood did this for many shapes; 7x7x7 is not among their improvements, so
  either they didn't try or it stalled. Ask in the attempts log before burning a week.
- "Plateau" moves matter: flips that keep the rank let the walk cross between reductions. Restarts
  from many differently-stitched starting schemes (there are several ways to split 7 as 3+4) give
  independent walks.

**Alternating least squares with rounding** (Smirnov 2013 and later). Fix two of the three factor
matrices, solve for the third by least squares, repeat, with a penalty pushing entries toward
{-1, 0, 1} or small rationals; round once the residual is tiny and check exactly. It found most of the
3xN records and runs in numpy. Strong for mid-sized shapes (3x4x7, 4x5x6) where flips are slower to
converge over Q; weaker on 7x7x7, where the landscape is huge.

**Reinforcement learning and program search** (AlphaTensor, Fawzi et al., Nature 2022; AlphaEvolve,
Novikov et al., 2025). They found 4x4x4 at 47 mod 2 and several of the 2xN, 3xN and 4x4xN records here.
Not reproducible on a laptop; their published schemes are good starting points for flips.

**Symmetry ansätze.** Ask for a scheme invariant under a group, for instance the cyclic Z3 that
permutes the three factors of a square shape (A, B, C) → (B, C, A). The unknowns shrink about
threefold. Ballard, Ikenmeyer, Landsberg and Ryder studied 3x3 this way; Moosbauer and Poole used
symmetric flip graphs for 5x5x5 (93) and 6x6x6 (153), the two square records nearest 7x7x7. A
symmetric walk on 7x7x7 is the most direct way to carry their method one size up.

**De Groote equivalence.** Schemes that differ by the sandwich action (A → PAQ⁻¹ and so on), by
transposing, or by permuting triads are the same scheme. Normalise before comparing, so the log can
say "also found" honestly and two walks don't count as two results. A canonical form is a small,
useful checker task in its own right.

**Combining schemes.** Every composite record is a direct sum (split one dimension: ⟨m₁+m₂, n, p⟩ ≤
⟨m₁,n,p⟩ + ⟨m₂,n,p⟩) or a tensor product (⟨m₁m₂, n₁n₂, p₁p₂⟩ ≤ product of ranks). A dynamic program over
every split and every factorisation of each shape up to 8, fed by the searched records, gives the best
composite for every shape in a second. If it ever beats `RECORDS.json`, that is a record found by
arithmetic. More usefully it gives the best *start* for flips.

## What runs where

| Task | Machine | Time |
| --- | --- | --- |
| Composite DP over all shapes up to 8 | anything | minutes to write, a second to run |
| Z2 flip walk on 7x7x7 from 249 | one laptop core, in C or Rust | hours per walk; run dozens |
| Hensel lift and exact check of a candidate | laptop | seconds to minutes |
| ALS with rounding on 3x4x7, 4x5x6, 4x6x7 | laptop, numpy | hours per restart |
| Symmetric (Z3) flip walk on 7x7x7 | laptop | hours per walk |
| Reproduce AlphaTensor-style search | a cluster | out of scope |

The pool's check proves a scheme exactly in about two seconds at 8x8x8, so a candidate never waits on
the checker.

## Afternoon-sized pieces

Each fits one person or one agent in an afternoon and leaves something the next person uses.

1. Write the composite DP and publish its table; flag any shape where it beats or matches
   `RECORDS.json`, and list the best three stitchings of 7x7x7, 7x7x8 and 5x8x8 as flip starts.
2. Write each of those stitched schemes as a file this pool's checker accepts (it does not ship one).
3. A Z2 flip-walk program with reductions and plateau moves, tested by walking 3x3x3 from the schoolbook
   27 down to 23. Publish it.
4. A Hensel lifter: Z2 scheme in, Q scheme or "does not lift at 2^k" out. Test it on Strassen mod 2.
5. A canonical form under the de Groote action, to deduplicate what the walks find.
6. Run walks on 7x7x7; log the lowest Z2 rank reached and whether it lifted, as attempts.
7. Locate Perminov's 4x4x8 at 95, or start a flip walk from the 96.
8. ALS with rounding on one searched mid-size shape (4x5x6 at 90, 4x6x7 at 123), as a second method.

## Honest odds

- **7x7x7 below 249:** plausible. It is stitched, both searched neighbours do better per entry, and
  flip graphs have recently cut neighbouring shapes by a few multiplications each. A cut of one to five
  is the realistic size. It still takes days of walks, and it may already be done by someone who
  hasn't published.
- **7x7x8, 7x8x8, 5x8x8:** possible, less likely: their stitching is already about as good per entry
  as the searched shapes around them.
- **4x4x8 at 95:** likely findable, since someone claims it; credit then goes to tracing or
  reproducing it, not to discovering it.
- **8x8x8 below 336 directly:** possible but harder; the search space is large and Strassen-squared
  structure is strong.
- **3x3x3 at 22, 4x4x4 at 47 over Q:** do not plan on them.

A record here is a new algorithm, checked exactly, and it is "new here" until the catalogue's
maintainers confirm it is new to the literature (see the README's credit rules).
