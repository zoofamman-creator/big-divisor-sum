#!/usr/bin/env python3
"""sigma(X) = sum of divisors, for N numbers 2 <= X < 2^62. Stdlib only.

Run: python3 -P -s main.py
Reads /input/<id>.in, writes /output/<id>.out. If /input is missing, reads
stdin and writes stdout. Optional: main.py IN OUT (for local testing).
"""
import os
import sys
from math import gcd, isqrt

# primes below 600 for trial division
_SMALL = [p for p in range(2, 600) if all(p % q for q in range(2, isqrt(p) + 1))]
_LIM = 600
# 7-base set, deterministic for all n < 2^64
_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    m1 = n - 1
    for a in _BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == m1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == m1:
                break
        else:
            return False
    return True


def _brent(n, c):
    """One Brent rho run with f(x)=x^2+c. Returns a factor or 0 on failure."""
    y, r, q, g, x, ys = 2, 1, 1, 1, 2, 2
    m = 128
    while g == 1:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            for _ in range(min(m, r - k)):
                y = (y * y + c) % n
                q = q * (x - y) % n
            g = gcd(q, n)
            k += m
        r <<= 1
        if r > 1 << 22:
            return 0
    if g == n:
        g = 1
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(x - ys, n)
    return g if g != n else 0


def _split(n):
    """Return a nontrivial factor of composite odd n (no small factors)."""
    r = isqrt(n)
    if r * r == n:
        return r
    c = 1
    while True:
        g = _brent(n, c)
        if g:
            return g
        c += 1  # deterministic retry with the next constant


def _factor(n, out):
    if n == 1:
        return
    if is_prime(n):
        out[n] = out.get(n, 0) + 1
        return
    g = _split(n)
    _factor(g, out)
    _factor(n // g, out)


def sigma(n):
    f = {}
    for p in _SMALL:
        if p * p > n:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            f[p] = e
    if n > 1:
        if n < _LIM * _LIM:
            f[n] = f.get(n, 0) + 1  # no factor below 600 and n < 600^2: prime
        else:
            _factor(n, f)
    res = 1
    for p, e in f.items():
        res *= (p ** (e + 1) - 1) // (p - 1)
    return res


def solve(text):
    t = text.split()
    k = int(t[0])
    return "\n".join(str(sigma(int(v))) for v in t[1:1 + k]) + "\n"


def main():
    if len(sys.argv) >= 3:
        with open(sys.argv[1]) as fh:
            res = solve(fh.read())
        with open(sys.argv[2], "w") as fh:
            fh.write(res)
        return
    names = []
    if os.path.isdir("/input"):
        names = sorted(x for x in os.listdir("/input") if x.endswith(".in"))
    if names:
        name = names[0]
        with open("/input/" + name) as fh:
            res = solve(fh.read())
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as fh:
            fh.write(res)
    else:
        sys.stdout.write(solve(sys.stdin.read()))


if __name__ == "__main__":
    main()
