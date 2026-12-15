import os
import sys
from math import gcd, isqrt, prod

# Primes up to 1000 and their product (primorial), built once at startup.
# One gcd against the primorial reveals every prime factor <= 1000 at once,
# in C, instead of 168 Python trial divisions.
_bs = bytearray(b"\x01") * 1001
_bs[0:2] = b"\x00\x00"
for _i in range(2, 32):
    if _bs[_i]:
        _bs[_i * _i:1001:_i] = b"\x00" * ((1000 - _i * _i) // _i + 1)
PRIMES = [i for i in range(2, 1001) if _bs[i]]
PRIMORIAL = prod(PRIMES)
del _bs, _i

# Polynomial constant for the rho walk; bumped on every fresh walk so a
# retry never repeats a walk that already failed (full collision / cap).
_walk_seed = 0


def is_prime(n):
    """Deterministic Miller-Rabin for n < 2^64 (n odd, no factor <= 1000).

    Tiered proven base sets: {2,7,61} below 4,759,123,141;
    {2,13,23,1662803} below 1,122,004,669,633; Sinclair's seven bases
    {2,325,9375,28178,450775,9780504,1795265022} below 2^64.  The small
    sets are only used inside their proven range, so strong pseudoprimes
    to small bases are still caught.
    """
    if n < 4759123141:
        bases = (2, 7, 61)
    elif n < 1122004669633:
        bases = (2, 13, 23, 1662803)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    nm1 = n - 1
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == nm1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == nm1:
                break
        else:
            return False
    return True


def strip_small(n, out):
    """Divide out every prime factor <= 1000 (with multiplicity)."""
    g = gcd(n, PRIMORIAL)
    if g == 1:
        return n
    for p in PRIMES:
        if p * p > g:
            break
        if g % p == 0:
            while n % p == 0:
                n //= p
                out.append(p)
            while g % p == 0:
                g //= p
            if g == 1:
                return n
    if g > 1:
        # Whatever is left of g is a single prime <= 1000.
        while n % g == 0:
            n //= g
            out.append(g)
    return n


def packed_brent(comps, factors, pending):
    """Brent Pollard rho on several composite moduli at once.

    comps is a list of [owner, m] with m composite.  Iterating
    y = y*y + c modulo N = prod(m) runs the same walk modulo every m
    simultaneously (componentwise), so the big-int arithmetic in C does
    the work of len(comps) Python loops.  A batch gcd against N reveals
    a split for whichever components collided; solved components are
    removed and the walk state is reduced modulo the smaller product,
    so the remaining components keep their progress.
    Split-off parts go to `pending` as (owner, part); a remainder that
    turns prime is recorded directly in factors[owner].
    """
    global _walk_seed
    _walk_seed += 1
    c = _walk_seed
    N = 1
    for _, m in comps:
        N *= m
    y = 2
    r = 1
    q = 1
    while comps:
        x = y
        for _ in range(r):
            y = (y * y + c) % N
        k = 0
        while k < r:
            batch = r - k
            if batch > 128:
                batch = 128
            for _ in range(batch):
                y = (y * y + c) % N
                q = q * (x - y) % N
            k += batch
            g = gcd(q, N)
            if g == 1:
                continue
            # Extract per-component splits from this batch, then keep
            # walking: reducing y and x modulo the smaller product
            # preserves every remaining component's progress.
            keep = []
            for owner, m in comps:
                d = gcd(g, m)
                if d == 1:
                    keep.append([owner, m])
                elif d == m:
                    # Full collision: retry this one later, fresh walk.
                    pending.append((owner, m))
                else:
                    pending.append((owner, d))
                    m //= d
                    if m == 1:
                        pass
                    elif is_prime(m):
                        factors[owner].append(m)
                    else:
                        keep.append([owner, m])
            comps = keep
            if not comps:
                return
            N = 1
            for _, m in comps:
                N *= m
            y %= N
            x %= N
            q = 1
        r <<= 1
        if r > 1 << 22:
            # Unlucky walk: hand everything back for a fresh seed.
            for owner, m in comps:
                pending.append((owner, m))
            return


def factor_all(numbers):
    """Return a list of sorted prime-factor lists, one per input."""
    factors = [[] for _ in numbers]
    # Work stack of (owner, chunk) still to be factored.
    stack = [(i, n) for i, n in enumerate(numbers)]
    comps = []
    while stack or comps:
        while stack:
            owner, n = stack.pop()
            if n == 1:
                continue
            n = strip_small(n, factors[owner])
            if n == 1:
                continue
            root = isqrt(n)
            if root * root == n:
                stack.append((owner, root))
                stack.append((owner, root))
                continue
            if is_prime(n):
                factors[owner].append(n)
            else:
                comps.append([owner, n])
        if comps:
            # Smallest first: moduli of similar size (and usually similar
            # smallest factor) walk together, so groups shrink evenly
            # instead of one hard modulus carrying easy ones at packed
            # cost.  Measured faster than largest-first or unsorted.
            comps.sort(key=lambda comp: comp[1])
            group, comps = comps[:4], comps[4:]
            pending = []
            packed_brent(group, factors, pending)
            stack.extend(pending)
    for f in factors:
        f.sort()
    return factors


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    count = nums[0]
    values = nums[1:1 + count]
    # Dedupe: the same X may appear more than once.
    uniq = {}
    order = []
    for v in values:
        if v not in uniq:
            uniq[v] = len(order)
            order.append(v)
    factored = factor_all(order)
    lines = [" ".join(map(str, factored[uniq[v]])) for v in values]
    return "\n".join(lines) + "\n"


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + out_name, "w") as fh:
            fh.write(solve(data))
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
