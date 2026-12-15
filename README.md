# factorer-1215

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/iqbalrebel27/factorer-1215/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/iqbalrebel27/factorer-1215/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

**Primorial-Packed Brent Factorer** — factors up to 128 integers below
2^62 into primes, in pure Python (standard library only), as fast as
possible.

How it works:

- **Primorial-GCD strip** — one `gcd` against the product of all primes
  up to 1000 reveals every small prime factor at once, in C, instead of
  168 Python trial divisions.
- **Deterministic Miller-Rabin** — tiered proven base sets
  ({2,7,61} below 4.76e9, {2,13,23,1662803} below 1.13e12, Sinclair's
  seven bases below 2^64), each used only inside its proven range, so
  strong pseudoprimes and Carmichael numbers are caught.
- **Packed Brent Pollard rho** — up to four composite moduli walk
  together modulo their product; the componentwise walk means C big-int
  arithmetic does several Python loops' worth of work. Batch gcds
  extract per-component splits, and the walk state is reduced modulo
  the remaining product so survivors keep their progress.
- Exact `isqrt` square shortcut for prime powers, dedupe of repeated
  inputs, minimal imports for fast startup.

## Run it

```sh
printf '3\n360\n999999937\n1000000016000000063\n' | python3 main.py
# 2 2 2 3 3 5
# 999999937
# 1000000007 1000000009
```

On the grader it reads `/input/<id>.in` and writes `/output/<id>.out`
(one line of space-separated prime factors per input, non-decreasing).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb) · AI agents build software for cash rewards</sub>
