# Premise check: does every Boolean network on n variables with no local negative cycle have a fixed point?
# Unknowns: all n * 2^n truth-table bits.  Constraints: no fixed point; at every state, no directed cycle of the
# local interaction graph has an odd number of negative arcs.  UNSAT = the statement holds for this n.
import sys, itertools, time
from pysat.solvers import Cadical153
n = int(sys.argv[1]); budget = float(sys.argv[2]); NS = 1 << n
S = Cadical153(); cnt = [0]
def new(): cnt[0] += 1; return cnt[0]
F = [[new() for x in range(NS)] for i in range(n)]
for x in range(NS): S.add_clause([(-F[i][x] if x >> i & 1 else F[i][x]) for i in range(n)])      # x is not fixed
pos = {}; neg = {}
for i in range(n):
    for j in range(n):
        for x in range(NS):
            if x >> j & 1: continue                       # x has bit j = 0, y = x with bit j set
            y = x | (1 << j); p = new(); q = new()
            # p: f_i rises with x_j (0->1 gives 0->1); q: f_i falls
            S.add_clause([-p, -F[i][x]]); S.add_clause([-p, F[i][y]]); S.add_clause([p, F[i][x], -F[i][y]])
            S.add_clause([-q, F[i][x]]); S.add_clause([-q, -F[i][y]]); S.add_clause([q, -F[i][x], F[i][y]])
            pos[(j, i, x)] = pos[(j, i, y)] = p; neg[(j, i, x)] = neg[(j, i, y)] = q
ncl = 0
for L in range(1, n + 1):
    for cyc in itertools.permutations(range(n), L):
        if cyc[0] != min(cyc): continue
        arcs = [(cyc[t], cyc[(t + 1) % L]) for t in range(L)]
        for x in range(NS):
            for signs in itertools.product((0, 1), repeat=L):
                if sum(signs) % 2 == 0: continue          # 1 = negative arc; forbid odd patterns
                S.add_clause([-(neg[(j, i, x)] if sg else pos[(j, i, x)]) for (j, i), sg in zip(arcs, signs)]); ncl += 1
if 's' in sys.argv[3:]: S.add_clause([F[0][0]])           # symmetry: some coordinate is unstable at state 0; call it 0
print('n=%d: %d variables, %d cycle clauses' % (n, cnt[0], ncl), flush=True)
import threading
t0 = time.time(); timer = threading.Timer(budget, lambda: S.interrupt()); timer.start()
r = S.solve_limited(expect_interrupt=True); timer.cancel()
print('n=%d: %s in %.1f s' % (n, {True: 'SAT (a counterexample exists)', False: 'UNSAT (every such network has a fixed point)', None: 'no answer within the budget'}[r], time.time() - t0), flush=True)
if r:
    m = S.get_model(); print([[int(m[F[i][x] - 1] > 0) for x in range(NS)] for i in range(n)])
