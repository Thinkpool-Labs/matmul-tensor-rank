"""Prove or refute that a scheme multiplies matrices.

    python checker/verify.py schemes/2x2x2-r7-strassen.json

A scheme for the format <n, m, p> (A is n x m, B is m x p) is r triads (u, v, w) with rational
entries, u indexed by (i, j), v by (j, k), w by (k, i), all row-major. It is correct when

    sum_r u_r[i,j] * v_r[j',k] * w_r[k',i'] = [j = j'] [k = k'] [i = i']

for every index, i.e. C^T = sum_r (u_r . A)(v_r . B) w_r. The check is a proof, not a test:
every triad is scaled to integers, a bound B on every entry of the sum is computed, and the
identity is checked exactly modulo enough primes that their product exceeds 2B + 1. Two integers
below B in size that agree modulo such a product are equal.

Prints one JSON line. Exit 0 = VALID, 1 = INVALID, 2 = malformed.
"""
from __future__ import annotations

import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

MAX_DIM = 8
MAX_DIGITS = 40
PRIMES = [2147483647, 2147483629, 2147483587, 2147483579, 2147483563, 2147483549, 2147483543,
          2147483497, 2147483489, 2147483477, 2147483423, 2147483399, 2147483353, 2147483323,
          2147483269, 2147483249, 2147483237, 2147483179, 2147483171, 2147483137]


COEFF = re.compile(r"^-?[0-9]{1,%d}(/[1-9][0-9]{0,%d})?$" % (MAX_DIGITS, MAX_DIGITS - 1))


def frac(x) -> Fraction:
    """An integer, or a string 'p' or 'p/q' of at most 40 digits each. Checked by shape before
    anything is parsed: Fraction('1e30000000') would build a 30-million-digit number first."""
    if isinstance(x, bool) or not isinstance(x, (int, str)):
        raise ValueError("coefficients are integers or strings like '-1/2', never floats")
    if isinstance(x, int):
        if abs(x) >= 10**MAX_DIGITS:
            raise ValueError("coefficient too large")
        return Fraction(x)
    if not COEFF.match(x):
        raise ValueError(f"coefficient {x[:60]!r} is not an integer or p/q of at most {MAX_DIGITS} digits")
    return Fraction(x)


def parse(s: dict):
    extra = set(s) - {"format", "field", "U", "V", "W", "author", "note", "source"}
    if extra:
        raise ValueError(f"unknown keys: {sorted(extra)}")
    fmt = s["format"]
    if not (isinstance(fmt, list) and len(fmt) == 3
            and all(isinstance(v, int) and not isinstance(v, bool) for v in fmt)):
        raise ValueError("format is a list of three integers")
    n, m, p = fmt
    if not all(1 <= d <= MAX_DIM for d in (n, m, p)):
        raise ValueError(f"each dimension is 1..{MAX_DIM}")
    if s.get("field", "Q") != "Q":
        raise ValueError("only field 'Q' is checked in this version")
    U, V, W = s["U"], s["V"], s["W"]
    if not (len(U) == len(V) == len(W)) or len(U) == 0:
        raise ValueError("U, V and W need the same, nonzero number of rows (the rank)")
    shapes = (n * m, m * p, p * n)
    rows = []
    for name, mat, size in (("U", U, shapes[0]), ("V", V, shapes[1]), ("W", W, shapes[2])):
        if any(len(row) != size for row in mat):
            raise ValueError(f"every row of {name} has {size} entries for <{n},{m},{p}>")
        rows.append([[frac(x) for x in row] for row in mat])
    return (n, m, p), rows


def integer_rows(rows):
    """Scale each triad's three vectors to integers; return them and per-triad weights.

    Triad r becomes c_r * u'_r (x) v'_r (x) w'_r with integer vectors and integer c_r, after the
    whole identity is multiplied by D = lcm of the scale products.
    """
    U, V, W = rows
    scaled, denoms = [], []
    for u, v, w in zip(U, V, W):
        trip, d = [], 1
        for vec in (u, v, w):
            l = math.lcm(*(x.denominator for x in vec)) if vec else 1
            trip.append([int(x * l) for x in vec])
            d *= l
        scaled.append(trip)
        denoms.append(d)
    D = math.lcm(*denoms)
    weights = [D // d for d in denoms]
    return scaled, weights, D


def target(n, m, p):
    T = np.zeros((n * m, m * p, p * n), dtype=np.int64)
    for i in range(n):
        for j in range(m):
            for k in range(p):
                T[i * m + j, j * p + k, k * n + i] = 1
    return T


def check(scheme: dict) -> dict:
    (n, m, p), rows = parse(scheme)
    scaled, weights, D = integer_rows(rows)
    bound = sum(w * max(map(abs, u), default=0) * max(map(abs, v), default=0)
                * max(map(abs, x), default=0) for (u, v, x), w in zip(scaled, weights))
    bound = max(bound, D) + 1
    T = target(n, m, p)
    modulus, used = 1, 0
    for q in PRIMES:
        if modulus > 2 * bound:
            break
        acc = np.zeros_like(T)
        for (u, v, x), w in zip(scaled, weights):
            a = np.array([(w * c) % q for c in u], dtype=np.int64)
            b = np.array([c % q for c in v], dtype=np.int64)
            c3 = np.array([c % q for c in x], dtype=np.int64)
            ab = np.multiply.outer(a, b) % q
            acc = (acc + np.multiply.outer(ab, c3) % q) % q
        if not np.array_equal(acc, (T * (D % q)) % q):
            bad = int(np.count_nonzero(acc != (T * (D % q)) % q))
            return {"verdict": "INVALID", "format": [n, m, p], "rank": len(scaled),
                    "reason": f"the identity fails: {bad} coefficients wrong modulo {q}"}
        modulus *= q
        used += 1
    if modulus <= 2 * bound:
        return {"verdict": "INVALID", "format": [n, m, p], "rank": len(scaled),
                "reason": "coefficients too large to certify with the checker's primes"}
    return {"verdict": "VALID", "format": [n, m, p], "rank": len(scaled), "field": "Q",
            "reason": f"identity proved exactly ({used} primes, entry bound {bound.bit_length()} bits)"}


def canonical(fmt) -> str:
    """The rank of <n,m,p> is the same for every order of n, m, p."""
    return "x".join(str(d) for d in sorted(fmt))


def main(argv) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    try:
        out = check(json.loads(Path(argv[1]).read_text(encoding="utf-8")))
    except Exception as e:
        print(json.dumps({"verdict": "MALFORMED", "reason": str(e)}))
        return 2
    print(json.dumps(out))
    return 0 if out["verdict"] == "VALID" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
