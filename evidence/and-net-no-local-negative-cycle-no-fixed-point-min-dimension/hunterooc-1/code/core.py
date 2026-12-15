# And-nets: P[i], N[i] = positive / negated inputs of node i (f_i = AND of those literals).
# Claim under test (state-free form of "no local negative cycle"):
#   arc j->i is active at x iff every OTHER literal of f_i is true at x, so a cycle C of the signed
#   digraph lies inside some local graph iff the requirements "all other literals of each cycle node
#   are true" are consistent.  Hence: no local negative cycle  <=>  every negative simple cycle C has
#   a CONFLICT: a variable l and cycle nodes i, i' with l in P[i], l in N[i'], l != pred_C(i), l != pred_C(i').
import itertools, random
from collections import deque
import numpy as np

def bad_cycle(n, P, N):
    """A negative simple cycle with no conflict (as a node list), or None.  Prunes every path that already conflicts."""
    out = [[] for _ in range(n)]
    for i in range(n):
        for j in P[i]: out[j].append((i, 0))
        for j in N[i]: out[j].append((i, 1))
    def add(req, i, pred):
        """requirements of node i given its cycle predecessor; None if inconsistent"""
        new = None
        for l in P[i]:
            if l != pred:
                r = req.get(l)
                if r == 0: return None
                if r is None:
                    if new is None: new = dict(req)
                    new[l] = 1
        cur = new if new is not None else req
        for l in N[i]:
            if l != pred:
                r = cur.get(l)
                if r == 1: return None
                if r is None:
                    if new is None: new = dict(req)
                    new[l] = 0; cur = new
        return cur
    for s in range(n):
        stack = [(s, [s], 0, {})]
        while stack:
            v, path, par, req = stack.pop()
            for (u, sg) in out[v]:
                if u == s:
                    if (par ^ sg) and add(req, s, v) is not None: return path
                elif u > s and u not in path:
                    r2 = add(req, u, v)
                    if r2 is not None: stack.append((u, path + [u], par ^ sg, r2))
    return None

def local_negative_cycle_bruteforce(n, P, N):
    """Reference check over all 2^n states: balance of every strongly connected component of every local graph."""
    def f(i, x): return int(all(x >> j & 1 for j in P[i]) and not any(x >> j & 1 for j in N[i]))
    for x in range(1 << n):
        fx = [f(i, x) for i in range(n)]
        out = [[] for _ in range(n)]
        for i in range(n):
            for j in P[i]:
                if f(i, x ^ (1 << j)) != fx[i]: out[j].append((i, 0))
            for j in N[i]:
                if f(i, x ^ (1 << j)) != fx[i]: out[j].append((i, 1))
        for s0 in range(n):                       # negative closed walk through s0?
            seen = {(s0, 0)}; dq = deque([(s0, 0)])
            while dq:
                v, par = dq.popleft()
                for (u, sg) in out[v]:
                    q = (u, par ^ sg)
                    if q == (s0, 1): return x
                    if q not in seen: seen.add(q); dq.append(q)
    return None

def fixed_points(n, P, N):
    X = np.arange(1 << n, dtype=np.uint32)
    B = [((X >> j) & 1).astype(bool) for j in range(n)]
    ok = np.ones(1 << n, dtype=bool)
    for i in range(n):
        fi = np.ones(1 << n, dtype=bool)
        for j in P[i]: fi &= B[j]
        for j in N[i]: fi &= ~B[j]
        ok &= (fi == B[i])
        if not ok.any(): return 0
    return int(ok.sum())

if __name__ == '__main__':
    rng = random.Random(5); agree = 0; tot = 0; pos = 0
    for n in (3, 4, 5, 6, 7):
        for _ in range(4000 if n < 7 else 800):
            dens = rng.choice([0.15, 0.3, 0.5])
            P = [set() for _ in range(n)]; N = [set() for _ in range(n)]
            for i in range(n):
                for j in range(n):
                    r = rng.random()
                    if r < dens / 2: P[i].add(j)
                    elif r < dens: N[i].add(j)
            a = bad_cycle(n, P, N) is None
            b = local_negative_cycle_bruteforce(n, P, N) is None
            tot += 1; agree += (a == b); pos += b
    print('state-free test vs brute force over all states: agree on %d of %d random and-nets (%d of them have no local negative cycle)' % (agree, tot, pos))
