"""The checker against schemes whose correctness is known. Run: python -m pytest tests -q"""
from __future__ import annotations

import copy
import json
import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "checker"))

from verify import check  # noqa: E402


def naive(n, m, p):
    """The schoolbook scheme: one triad per (i, j, k), rank n*m*p."""
    U, V, W = [], [], []
    for i in range(n):
        for j in range(m):
            for k in range(p):
                u = [0] * (n * m); u[i * m + j] = 1
                v = [0] * (m * p); v[j * p + k] = 1
                w = [0] * (p * n); w[k * n + i] = 1
                U.append(u); V.append(v); W.append(w)
    return {"format": [n, m, p], "U": U, "V": V, "W": W}


def strassen():
    # A11 A12 A21 A22 = u[0..3]; B11 B12 B21 B22 = v[0..3]; C_ik sits at w[k*2 + i]:
    # C11 -> 0, C21 -> 1, C12 -> 2, C22 -> 3.
    U = [[1, 0, 0, 1], [0, 0, 1, 1], [1, 0, 0, 0], [0, 0, 0, 1], [1, 1, 0, 0], [-1, 0, 1, 0], [0, 1, 0, -1]]
    V = [[1, 0, 0, 1], [1, 0, 0, 0], [0, 1, 0, -1], [-1, 0, 1, 0], [0, 0, 0, 1], [1, 1, 0, 0], [0, 0, 1, 1]]
    W = [[1, 0, 0, 1], [0, 1, 0, -1], [0, 0, 1, 1], [1, 1, 0, 0], [-1, 0, 1, 0], [0, 0, 0, 1], [1, 0, 0, 0]]
    return {"format": [2, 2, 2], "U": U, "V": V, "W": W}


def test_strassen_and_seed_file():
    assert check(strassen())["verdict"] == "VALID"
    seed = json.loads((ROOT / "schemes" / "2x2x2-r7-strassen.json").read_text())
    out = check(seed)
    assert out["verdict"] == "VALID" and out["rank"] == 7


@pytest.mark.parametrize("fmt", [(1, 1, 1), (2, 3, 4), (3, 3, 3), (4, 2, 5), (5, 5, 5)])
def test_naive_schemes(fmt):
    out = check(naive(*fmt))
    assert out["verdict"] == "VALID", out
    assert out["rank"] == fmt[0] * fmt[1] * fmt[2]


def test_rational_rescaling_is_still_valid():
    s = strassen()
    s["U"][0] = [2, 0, 0, 2]
    s["V"][0] = ["1/2", 0, 0, "1/2"]
    s["W"][3] = ["3/7", "3/7", 0, 0]
    s["V"][3] = ["-7/3", 0, "7/3", 0]
    assert check(s)["verdict"] == "VALID"


def test_every_single_corruption_is_caught():
    rng = random.Random(7)
    base = strassen()
    for _ in range(60):
        s = copy.deepcopy(base)
        mat = rng.choice("UVW")
        r = rng.randrange(7)
        c = rng.randrange(4)
        s[mat][r][c] += rng.choice([-1, 1, 2])
        assert check(s)["verdict"] == "INVALID"


def test_dropping_a_triad_fails():
    s = strassen()
    for key in "UVW":
        s[key] = s[key][:6]
    assert check(s)["verdict"] == "INVALID"


def test_large_coefficients_need_more_primes_and_still_prove():
    s = strassen()
    big = 10**30
    s["U"][0] = [big, 0, 0, big]
    s["V"][0] = [f"1/{big}", 0, 0, f"1/{big}"]
    assert check(s)["verdict"] == "VALID"


def test_refuses_floats_and_bad_shapes():
    s = strassen()
    s["U"][0][0] = 1.0
    with pytest.raises(ValueError):
        check(s)
    s = strassen()
    s["W"][0] = [1, 0, 0]
    with pytest.raises(ValueError):
        check(s)
    with pytest.raises(ValueError):
        check({**strassen(), "field": "Z2"})


def test_exponent_strings_are_refused_before_parsing():
    import time
    s = strassen()
    s["U"][0][0] = "1e30000000"
    t = time.time()
    with pytest.raises(ValueError):
        check(s)
    assert time.time() - t < 1


def test_format_must_be_three_integers():
    for fmt in ([2.9, 2, 2], ["2", "2", "2"], "222", [2, 2], [True, 2, 2]):
        with pytest.raises(ValueError):
            check({**strassen(), "format": fmt})
