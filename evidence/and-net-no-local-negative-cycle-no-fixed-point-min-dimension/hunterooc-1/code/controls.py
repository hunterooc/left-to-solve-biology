import sys; sys.path.insert(0, '.')
import random, itertools, time
import cgtest
from cgtest import column_test, local_negative_cycle, bitsof
from core import local_negative_cycle_bruteforce, fixed_points

def conflict_structure(n, P, N):
    """From an and-net (positive arcs acyclic): strict positive ancestors, sinks, attack, G, Delta (README definitions)."""
    anc = [0] * n; changed = True
    while changed:
        changed = False
        for x in range(n):
            a = anc[x]
            for p in P[x]: a |= (1 << p) | anc[p]
            if a != anc[x]: anc[x] = a; changed = True
    L = [anc[x] | (1 << x) for x in range(n)]
    att = [0] * n                                   # att[x]: set of y that x attacks
    for y in range(n):
        for u in range(n):
            for v in N[u]:                          # inhibition v -| u
                if L[y] >> u & 1:
                    for x in range(n):
                        if L[x] >> v & 1 and x != y: att[x] |= 1 << y
    G = [0] * n
    for x in range(n):
        for y in bitsof(att[x]): G[x] |= 1 << y; G[y] |= 1 << x
    delta = [0] * n
    for x in range(n):
        for y in bitsof(att[x]):
            if att[y] >> x & 1: continue
            if any(G[p] >> y & 1 for p in bitsof(anc[x])): continue
            delta[x] |= 1 << y
    used = set(p for x in range(n) for p in P[x])
    sinks = [x for x in range(n) if x not in used]
    return anc, sinks, G, delta

def ruet():
    # Lewis's labelling: b_i' = x_i ; a_i' = x_i AND b_i ; x_i' = NOT a_(i-1) AND NOT x_(i-2) AND NOT b_(i-2)
    x = lambda i: i % 4; b = lambda i: 4 + i % 4; a = lambda i: 8 + i % 4
    P = [set() for _ in range(12)]; N = [set() for _ in range(12)]
    for i in range(4):
        P[b(i)] = {x(i)}; P[a(i)] = {x(i), b(i)}; N[x(i)] = {a(i - 1), x(i - 2), b(i - 2)}
    return 12, P, N

if __name__ == '__main__':
    rng = random.Random(5); agree = 0; pos = 0
    for t in range(4000):
        n = rng.choice([3, 4, 5, 6]); P = []; N = []
        for i in range(n):
            ins = [j for j in range(n) if rng.random() < 0.35]
            p = set(j for j in ins if rng.random() < 0.5); P.append(p); N.append(set(ins) - p)
        mine = local_negative_cycle(n, [sorted(q) for q in P], [sorted(q) for q in N]) is not None
        ref = local_negative_cycle_bruteforce(n, P, N) is not None
        agree += (mine == ref); pos += ref
    print('cycle finder vs brute force on random nets (self-loops included): agree %d of 4000, with a cycle %d' % (agree, pos))
    n, P, N = ruet()
    print('Ruet: fixed points %s, my cycle finder: %s' % (fixed_points(n, P, N), local_negative_cycle(n, [sorted(q) for q in P], [sorted(q) for q in N])))
    anc, sinks, G, delta = conflict_structure(n, P, N)
    print('sinks', sinks, '| degrees', [bin(g).count('1') for g in G], '| arrows', sum(bin(d).count('1') for d in delta))
    # relabel: nonsinks first
    order = [v for v in range(n) if v not in sinks] + sinks; inv = {v: i for i, v in enumerate(order)}; k = n - len(sinks)
    adj = [sum(1 << inv[y] for y in bitsof(G[v])) for v in order]
    dl = [sum(1 << inv[y] for y in bitsof(delta[v])) for v in order]
    for fl in ('WUDAC', 'WUDACT'):
        t = time.time(); r = column_test(n, k, adj, fl, want_model=True)
        print('Ruet conflict graph, rules %s: %s after %d cycle cuts, %.2f s | model equals the true Delta: %s' % (fl, r[0], r[1], time.time() - t, r[2] == dl))
    # does the TRUE Delta satisfy every static rule and give a cycle-free saturated network?
    A0 = []
    for xx in range(n):
        A0.append([p for p in range(k) if p != xx and not (adj[p] & ~adj[xx]) and (adj[p] != adj[xx] or (xx < k and p < xx))])
    Pd = [[p for p in A0[xx] if not (adj[p] & dl[xx])] for xx in range(n)]; Bd = [list(bitsof(adj[xx] & ~dl[xx])) for xx in range(n)]
    print('saturated network of the true Delta: local negative cycle =', local_negative_cycle(n, Pd, Bd))
    # mutations: delete or add one edge of the conflict graph
    res = {'SAT': 0, 'UNSAT': 0}; tt = time.time(); cnt = 0
    for u in range(n):
        for v in range(u + 1, n):
            a2 = list(adj); a2[u] ^= 1 << v; a2[v] ^= 1 << u
            res[column_test(n, k, a2, 'WUDAC')[0]] += 1; cnt += 1
    print('single-edge mutations of the Ruet graph (%d): %s, %.3f s each' % (cnt, res, (time.time() - tt) / cnt))
