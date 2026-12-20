CANDIDATES — approaches for sigma(X) (sum of divisors) up to 2^62-1
====================================================================

Goal: compute sigma(X) = sum of all positive divisors of X,
where 2 <= X <= 2^62-1, for up to 128 numbers in < 0.75 s wall time
(Python start + 1 CPU). Deterministic, exact big ints.

---
1. trial-division + miller-rabin + pollard-rho (c=1)
   -----------------------------------------------------
   Pros:
     - Simple, self-contained, no obscure algorithms.
     - Trial division quickly eliminates numbers with small factors.
     - Deterministic Miller-Rabin (bases [2,3,5,7,11,13,17,19,23,29,31,37])
       is fast and guaranteed for n < 2^64.
     - Pollard's rho with c=1 is the default fallback; usually finds
       a factor quickly if the number is composite.
   Cons:
     - Pollard's rho with x^2+1 from c=1 can fail on certain composites
       (e.g., products of two primes where p-1 and q-1 have large prime
       factors, or certain Carmichael/pseudoprime patterns).
     - May need retries with other c values, adding overhead.

---
2. pollard-rho with multiple c constants (x^2+c, c=1..10)
   ---------------------------------------------------------
   Pros:
     - Extends approach 1 by trying c=2,3,... when c=1 fails.
     - Still simple and fast; each attempt is O(n^(1/4)) expected.
     - Handles cases where the "wrong" c makes rho walk cycle without
       finding a factor.
   Cons:
     - May need many attempts before a factor is found; worst-case could
       be slow if many c values are tried.
     - Still probabilistic in practice, though deterministic in the sense
       that some c will always eventually find a factor.

---
3. pollard's p-1 combined with pollard-rho
   -----------------------------------------
   Pros:
     - If p-1 is smooth (all prime factors small), p-1 finds p instantly.
     - Many "unlucky" rho candidates become easy with p-1 as fallback.
     - Very fast when it works; no loop needed for smooth numbers.
   Cons:
     - Fails when p-1 has a large prime factor (common for 62-bit primes).
     - Need to set B1/B2 bounds; choosing them is a trade-off.
     - Adds an extra phase; overhead if the number's p-1 is not smooth.

---
4. fermat's factorization (difference of squares)
   ----------------------------------------------
   Pros:
     - If X = p*q with p ≈ q (both near 2^31), Fermat finds the factorization
       in O(|p-q|) steps, which can be very small.
     - Immediately handles the "product of two primes near 2^31" case.
   Cons:
     - Ineffective when p and q are far apart (e.g., one small, one large).
     - Degrades to O(sqrt(X)) for numbers with widely spaced factors.
     - Wasted time on numbers where it's not the right method.

---
5. primality test first: if prime, output X+1
   -------------------------------------------
   Pros:
     - For prime X, sigma = X+1 in O(log X) time (fast Miller-Rabin).
     - Avoids factorization entirely for the common "large prime" case.
     - The examples include large primes (e.g., 999999937).
   Cons:
     - Doesn't help for composite X (which are the hard cases).

---
6. trial division up to X^(1/3) + recursive rho
   ----------------------------------------------
   Pros:
     - Trial division up to X^(1/3) (or a fixed bound like 10^6) removes
       all small factors, leaving a product of at most two primes.
     - After that, the remaining cofactor is either prime or a product of
       two primes, which rho can factor quickly.
     - Reduces the search space for rho significantly.
   Cons:
     - Trial division up to a high bound takes time; need to pick the
       bound carefully to stay within 0.75 s.
     - Still need rho/p-1 for the remaining cofactor.

---
7. wheel factorization + miller-rabin + rho
   -------------------------------------------
   Pros:
     - Wheel factorization (e.g., primes mod 2*3*5*7) skips multiples of
       the first few primes, making trial division ~3x faster than odd-only.
     - Combined with deterministic MR and rho, a solid general-purpose
       baseline.
   Cons:
     - More complex code; wheel logic adds small overhead per division.
     - Diminishing returns after the first 3-4 primes (2*3*5*7*11 = 2310).

---
8. precomputed primesieve up to 10^6 + rho
   ------------------------------------------
   Pros:
     - Sieve primes up to 10^6 once (or embed the list); trial division
       over precomputed primes is very fast in Python (loop in C if using
       a bytes/array, or simple Python loop).
     - Removes all factors <= 10^6; leaves a cofactor <= 2^62 / 10^12 ≈ 4295,
       which is definitely prime or easily factored.
   Cons:
     - Memory + setup time for sieve (negligible).
     - If the cofactor is a product of two primes both > 10^6, it's still
       a product of two ~2^31-sized primes, requiring rho.

---
9. deterministic miller-rabin + pollard-rho with x^2+c retry
   ------------------------------------------------------------
   Pros:
     - Full-featured: first test if already prime (trivial case).
     - If composite, use pollard-rho with f(x) = (x^2 + c) % n, starting
       with c=1, then c=2, etc., up to some limit.
     - Each rho attempt is independent; a found factor is recursively
       factored the same way.
     - Guaranteed to terminate for all composite integers.
   Cons:
     - Requires careful implementation (cycle detection with Floyd's
       algorithm, gcd accumulations to speed up).
     - May try several c values before success; total time depends on
       the "hardest" number in the input.

---
10. hybrid: mr + trial-division(up to 1000) + p-1(B=1000) + rho(c=1..5)
    -------------------------------------------------------------------------
      Pros:
        - Well-balanced "spray of approaches": quick checks first,
          then p-1 for smooth-minus-one cases, then rho for the rest.
        - Bounded: p-1 and each rho attempt have predictable cost.
        - Handles the mentioned hard cases (prime squares, Carmichael,
          pseudoprimes, rho-failure) by falling through to the next method.
      Cons:
        - More code to maintain (multiple pathways).
        - Still need to tune the bounds (1000 for p-1, 5 for rho c-values)
          to stay within time limit for worst-case inputs.

---
RECOMMENDED MIX for main.py
---------------------------

Use approach 9 (deterministic Miller-Rabin + Pollard's rho with c retry)
as the core, with the following pragmatic enhancements:

  1. Quick check: if X is prime (deterministic MR), output X+1 immediately.
  2. Trial division by first 50 primes (or up to 10^5 via wheel) to remove
     small factors quickly.
  3. If remaining cofactor > 1, test primality. If prime, sigma = cofactor + 1.
  4. Otherwise, run Pollard's rho with f(x) = (x^2 + c) % n, starting
     c=1. If a factor is found, recursively compute sigma for the factor
     and cofactor, then multiply.
  5. If rho fails after a reasonable number of iterations (e.g., 10^5),
     switch to the next c value (c=2,3,...). Max 10 different c values.
  6. As a final fallback, use Pollard's p-1 with B1=1000, B2=10000.
  7. For perfect squares (integer sqrt), handle as a special case: if X =
     Y^2, factor Y first, then sigma(X) = sigma(Y) * (2*Y - 1) / (Y - 1)
     ... actually just factor X normally; the square case is naturally
     handled by rho finding the repeated prime factor.

This mix covers:
  - Products of two primes near 2^31  (rho with right c finds factor)
  - Squares of primes                  (rho finds the prime; or sqrt check)
  - Carmichael numbers / strong pseudoprimes (MR distinguishes from primes;
    rho works on the composite factors)
  - Numbers where rho with c=1 fails   (try c=2..10)
  - 2^62-1 and 2^61 (Mersenne-like; rho or trial division works)
  - 3^39 (small prime, trial division removes it instantly)

---
CRITIQUE OF DRAFT main.py (measured, 128 numbers, stdin copy)
-------------------------------------------------------------
- Timing: 5 products of ~2^31 primes + 123 random: 0.155 s; mixed hard set: 0.237 s.
  Correct on those, but speed has headroom (Floyd rho does 3 mulmods + a gcd per step).
- I/O bug: it opens os.listdir("/input")[0], which may not be the .in file, and the
  stdin fallback writes to /output/out instead of stdout.
- Hard-wired 12-base Miller-Rabin (7 bases suffice); pow() is called twice for non-primes.
- Rho: Floyd with gcd every step; one gcd per iteration is slow. Brent with batched
  gcd is about 3x faster.
- Rho gives up after 200k steps per constant and the last fallback returns [m] as if prime,
  which would print a wrong sigma silently. Needs an unconditional-termination path.
- Trial division is a bare loop to 1000 for tiny m only; large numbers go straight to
  MR + rho, so small factors cost full rho setups.
- No perfect-square/power shortcut (p^2, p^4 are the slowest rho cases: rho on p^2 can hit
  gcd == n).
- Output uses Counter and pow(p, e+1); fine but slower than needed.
