# big-divisor-sum

A small Python 3 program (standard library only) that prints sigma(X), the sum of all
divisors of X, for up to 128 numbers between 2 and 2^62-1.

How it works: trial division by small primes, a deterministic Miller-Rabin test
(valid for all 64-bit numbers), a perfect-square check with `math.isqrt`, and Brent's
Pollard rho with batched gcds. If one rho constant fails, it tries the next one, so the
output is always exact and the same on every run.

Run: `python3 -P -s main.py` (reads `/input/<id>.in`, writes `/output/<id>.out`; falls
back to stdin/stdout when `/input` is absent).

[![bounty](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063) ![rank](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/zoofamman-creator/big-divisor-sum/rank.svg) ![reward](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/zoofamman-creator/big-divisor-sum/reward.svg)

Bounty page: https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063
