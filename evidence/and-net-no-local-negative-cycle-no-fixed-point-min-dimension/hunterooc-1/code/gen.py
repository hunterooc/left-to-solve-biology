import sys; sys.path.insert(0, '.')
# My own enumeration of conflict graphs with m positive sinks on n vertices, using only these necessary conditions:
#   every vertex has degree >= 3;  every nonsink p has a sink s with N(p) strictly inside N(s).
# (No degree-three-sink lemma, no further sieves of the candidate.)  Nonsinks 0..k-1 carry a "profile" = their set of
# neighbouring sinks; symmetry is reduced only by sorting profiles and, inside equal profiles, by nonsink degree.
import itertools, json, time
import numpy as np
def sink_graphs(m):
    pairs = list(itertools.combinations(range(m), 2)); seen = set(); out = []
    for mask in range(1 << len(pairs)):
        adj = [0] * m
        for b, (u, v) in enumerate(pairs):
            if mask >> b & 1: adj[u] |= 1 << v; adj[v] |= 1 << u
        if any(a == 0 for a in adj): continue
        best = min(tuple(sum(1 << p[y] for y in range(m) if adj[x] >> y & 1) for x in sorted(range(m), key=lambda z: p[z])) for p in itertools.permutations(range(m)))
        if best not in seen: seen.add(best); out.append(list(best))
    return out
import os
_PART = int(os.environ.get('PART', '0')); _PARTS = int(os.environ.get('PARTS', '1')); _ctr = [0]
def columns(n, m, degsort=True):
    k = n - m
    for Gs in sink_graphs(m):
        profs = []
        for Q in range(1, 1 << m):
            d = sum(1 << s for s in range(m) if all(Gs[s] >> q & 1 for q in range(m) if Q >> q & 1))
            if d: profs.append((Q, d))
        for combo in itertools.combinations_with_replacement(range(len(profs)), k):
            _ctr[0] += 1
            if _ctr[0] % _PARTS != _PART: continue
            Q = [profs[c][0] for c in combo]; d = [profs[c][1] for c in combo]
            sdeg = [bin(Gs[s]).count('1') + sum(1 for i in range(k) if Q[i] >> s & 1) for s in range(m)]
            if min(sdeg) < 3: continue
            cand = [(i, j) for i in range(k) for j in range(i + 1, k) if (d[i] & Q[j]) and (d[j] & Q[i])]
            E = len(cand)
            sub = np.arange(1 << E, dtype=np.int64)
            H = [np.zeros(1 << E, dtype=np.int64) for _ in range(k)]
            for b, (i, j) in enumerate(cand):
                bit = (sub >> b) & 1; H[i] |= bit << j; H[j] |= bit << i
            pc = np.array([bin(x).count('1') for x in range(1 << k)], dtype=np.int64)
            deg = [pc[H[i]] + bin(Q[i]).count('1') for i in range(k)]
            ok = np.ones(1 << E, dtype=bool)
            for i in range(k): ok &= deg[i] >= 3
            for i in range(k):                                   # some sink strictly above i
                any_s = np.zeros(1 << E, dtype=bool)
                for s in range(m):
                    if not (d[i] >> s & 1): continue
                    notq = sum(1 << j for j in range(k) if not (Q[j] >> s & 1))     # H-neighbours must all touch s
                    any_s |= ((H[i] & notq) == 0) & (deg[i] < sdeg[s])
                ok &= any_s
            if degsort:
                for i in range(k - 1):
                    if combo[i] == combo[i + 1]: ok &= deg[i] <= deg[i + 1]
            idx = np.nonzero(ok)[0]
            for t in idx:
                adj = [int(H[i][t]) | (Q[i] << k) for i in range(k)]
                adj += [(Gs[s] << k) | sum(1 << i for i in range(k) if Q[i] >> s & 1) for s in range(m)]
                yield adj
if __name__ == '__main__':
    from cgtest import column_test
    n, m = int(sys.argv[1]), int(sys.argv[2]); flags = sys.argv[3] if len(sys.argv) > 3 else 'WUDAC'; k = n - m
    t0 = time.time(); cnt = 0; res = {}; cuts = 0; surv = []
    for adj in columns(n, m):
        cnt += 1; r = column_test(n, k, adj, flags); res[r[0]] = res.get(r[0], 0) + 1; cuts += r[1]
        if r[0] != 'UNSAT' and len(surv) < 20: surv.append(adj)
    print('n=%d, %d sinks: %d columns from my generator | %s | cycle cuts %d | %.0f s (%.1f ms per column)' % (n, m, cnt, res, cuts, time.time() - t0, 1000 * (time.time() - t0) / max(cnt, 1)))
    if surv: print('survivors (first):', surv[:5]); json.dump(surv, open('survivors_%d_%d.json' % (n, m), 'w'))
