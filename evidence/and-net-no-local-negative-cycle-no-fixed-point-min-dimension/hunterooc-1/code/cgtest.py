# Independent terminal test for one conflict-graph column of the [12,12] candidate (written from the mathematics in
# the candidate's README, not from its code).  A column = a graph N on n vertices, nonsinks 0..k-1, sinks k..n-1.
# Question: is there a direction relation Delta on N meeting the necessary conditions of a minimum-order,
# minimum-arc counterexample, such that the saturated network (P_Delta, B_Delta) has no local negative cycle?
# SAT = "survivor" (cannot be excluded by these rules).  UNSAT = column excluded.
# Conditions used (flags can switch the optional ones on):
#   W   every nonempty independent set T has a vertex x with  {} != N(x)&T  subset of Delta(x)
#   U   every sink has a maximal independent set where it is the only enabled outsider
#   D   no opposite arrows; at least two neighbours of x are not targets of x
#   A   every nonsink p has a sink s with N(p) strictly inside N(s), N(p)&Delta(s) = {} and no p->j->s
#   C   the network with positive inputs P_Delta and negative inputs B_Delta has no local negative cycle (lazy)
#   T   (optional) no directed triangle in Delta
import itertools
from pysat.solvers import Cadical153

def popc(x): return bin(x).count('1')
def bitsof(x):
    while x:
        b = x & -x; yield b.bit_length() - 1; x ^= b

def state_masks(n):
    NS = 1 << n; full = (1 << NS) - 1; X = []
    for j in range(n):
        blk = (1 << (1 << j)) - 1; m = 0; period = 1 << (j + 1)
        for s in range(0, NS, period): m |= blk << (s + (1 << j))
        X.append(m)
    return X, full
_SM = {}

def local_negative_cycle(n, P, B):
    """P[x], B[x]: lists of positive / negative inputs.  Returns None or (state, [(src, dst, sign), ...]) a simple
    cycle with an odd number of negative arcs, all of whose arcs are active at that state."""
    if n not in _SM: _SM[n] = state_masks(n)
    X, full = _SM[n]
    act = {}
    for x in range(n):
        lits = [(p, 1) for p in P[x]] + [(q, 0) for q in B[x]]
        for idx, (j, sg) in enumerate(lits):
            m = full
            for idx2, (l, sg2) in enumerate(lits):
                if idx2 != idx: m &= X[l] if sg2 else (full ^ X[l])
            if m: act[(j, x)] = (m, sg)
    N2 = 2 * n; R = [[0] * N2 for _ in range(N2)]          # node v with parity bit: v*2 + parity
    for (j, x), (m, sg) in act.items():
        for par in (0, 1): R[j * 2 + par][x * 2 + (par if sg else 1 - par)] |= m
    for c in range(N2):
        Rc = R[c]
        for a in range(N2):
            ac = R[a][c]
            if ac:
                Ra = R[a]
                for b in range(N2):
                    t = ac & Rc[b]
                    if t: Ra[b] |= t
    best = None
    for v in range(n):
        m = R[v * 2][v * 2 + 1]
        if m: best = (v, m); break
    if best is None: return None
    v, m = best; s = (m & -m).bit_length() - 1
    arcs = [(j, x, sg) for (j, x), (mm, sg) in act.items() if mm >> s & 1]
    # shortest odd closed walk through v at state s, by BFS on the doubled graph
    out = {}
    for j, x, sg in arcs: out.setdefault(j, []).append((x, sg))
    start = (v, 0); prev = {start: None}; queue = [start]; goal = (v, 1); qi = 0
    while qi < len(queue):
        u = queue[qi]; qi += 1
        if u == goal: break
        for x, sg in out.get(u[0], []):
            w = (x, u[1] if sg else 1 - u[1])
            if w not in prev: prev[w] = (u, sg); queue.append(w)
    walk = []; u = goal
    while prev[u] is not None:
        pu, sg = prev[u]; walk.append((pu[0], u[0], sg)); u = pu
    walk.reverse()
    # split the closed walk at repeated vertices; one of the simple cycles is negative
    stack = []; pos = {}
    for (a, b, sg) in walk:
        if a not in pos: pos[a] = len(stack)
        stack.append((a, b, sg))
        if b in pos:
            cyc = stack[pos[b]:]; del stack[pos[b]:]
            for (a2, _, _) in cyc: pos.pop(a2, None)
            if sum(1 for (_, _, g) in cyc if not g) % 2 == 1: return s, cyc
    raise AssertionError('negative closed walk without a negative simple cycle')

def column_test(n, k, adj, flags='WUDAC', max_rounds=100000, want_model=False, fixed=None):
    V = range(n); sinks = list(range(k, n)); nonsinks = list(range(k)); full = (1 << n) - 1
    S = Cadical153(); nv = [0]
    def new(): nv[0] += 1; return nv[0]
    D = {}
    for x in V:
        for y in bitsof(adj[x]): D[(x, y)] = new()
    if fixed is not None:
        for (x, y), v in D.items(): S.add_clause([v if fixed[x] >> y & 1 else -v])
    andc = {}
    def AND(lits):
        key = tuple(sorted(lits))
        if len(key) == 1: return key[0]
        if key not in andc:
            a = new(); andc[key] = a
            for l in key: S.add_clause([-a, l])
            S.add_clause([a] + [-l for l in key])
        return andc[key]
    def en(x, g): return AND([D[(x, t)] for t in bitsof(g)])       # x enabled against the set g = N(x)&T
    # independent sets
    indep = [0]
    for v in V: indep += [T | (1 << v) for T in indep if not (adj[v] & T)]
    indep = [T for T in indep if T]
    nb = {}
    def nbh(T):
        r = 0
        for t in bitsof(T): r |= adj[t]
        return r
    maximal = [T for T in indep if (nbh(T) | T) == full]
    if 'D' in flags:
        for x in V:
            for y in bitsof(adj[x]):
                if x < y: S.add_clause([-D[(x, y)], -D[(y, x)]])
            nbrs = list(bitsof(adj[x])); d = len(nbrs)
            if d < 2: S.delete(); return ('UNSAT', 0) if not want_model else ('UNSAT', 0, None)
            for drop in nbrs: S.add_clause([-D[(x, y)] for y in nbrs if y != drop])   # at most d-2 targets
    if 'W' in flags:
        seen = set()
        for T in indep:
            cl = tuple(sorted({en(x, adj[x] & T) for x in bitsof(nbh(T))}))
            if cl not in seen: seen.add(cl); S.add_clause(list(cl))
    else:
        for T in maximal: S.add_clause([en(x, adj[x] & T) for x in bitsof(full ^ T)])
        for v in V: S.add_clause([D[(y, v)] for y in bitsof(adj[v])])
    if 'U' in flags:
        for s in sinks:
            us = []
            for T in maximal:
                if T >> s & 1: continue
                u = new(); us.append(u); S.add_clause([-u, en(s, adj[s] & T)])
                for x in bitsof(full ^ T):
                    if x != s: S.add_clause([-u, -en(x, adj[x] & T)])
            S.add_clause(us)
    if 'A' in flags:
        for p in nonsinks:
            opts = []
            for s in sinks:
                if adj[p] & ~adj[s] or adj[p] == adj[s]: continue       # need N(p) strictly inside N(s)
                a = new(); opts.append(a)
                for q in bitsof(adj[p]): S.add_clause([-a, -D[(s, q)]])
                for j in bitsof(adj[p] & adj[s]): S.add_clause([-a, -D[(p, j)], -D[(j, s)]])
            S.add_clause(opts)
    if 'T' in flags:
        for x in V:
            for y in bitsof(adj[x]):
                for z in bitsof(adj[y] & adj[x]):
                    if x < y and x < z: S.add_clause([-D[(x, y)], -D[(y, z)], -D[(z, x)]])
    # candidate positive inputs A0(x)
    A0 = []
    for x in V:
        c = []
        for p in nonsinks:
            if p == x: continue
            if adj[p] & ~adj[x]: continue
            if adj[p] != adj[x] or (x < k and p < x): c.append(p)
        A0.append(c)
    def pres_pos(x, p): return AND([-D[(x, q)] for q in bitsof(adj[p])])     # positive literal p present in row x
    rounds = 0
    while True:
        if not S.solve(): S.delete(); return ('UNSAT', rounds) if not want_model else ('UNSAT', rounds, None)
        if 'C' not in flags: break
        mdl = S.get_model(); val = lambda l: (mdl[abs(l) - 1] > 0) == (l > 0)
        delta = [sum(1 << y for y in bitsof(adj[x]) if val(D[(x, y)])) for x in V]
        P = [[p for p in A0[x] if not (adj[p] & delta[x])] for x in V]
        B = [list(bitsof(adj[x] & ~delta[x])) for x in V]
        r = local_negative_cycle(n, P, B)
        if r is None: break
        s, cyc = r; rounds += 1; cl = []
        for (j, x, sg) in cyc:
            cl.append(-pres_pos(x, j) if sg else D[(x, j)])                    # the cycle arc disappears
            for q in bitsof(adj[x] & delta[x]):                                # absent negative literal, false at s
                if q != j and (s >> q & 1): cl.append(-D[(x, q)])
            for p in A0[x]:                                                    # absent positive literal, false at s
                if p != j and (adj[p] & delta[x]) and not (s >> p & 1): cl.append(pres_pos(x, p))
        S.add_clause(cl)
        if rounds >= max_rounds: S.delete(); return ('LIMIT', rounds) if not want_model else ('LIMIT', rounds, None)
    mdl = S.get_model(); val = lambda l: (mdl[abs(l) - 1] > 0) == (l > 0)
    delta = [sum(1 << y for y in bitsof(adj[x]) if val(D[(x, y)])) for x in V]
    S.delete()
    return ('SAT', rounds, delta) if want_model else ('SAT', rounds)
