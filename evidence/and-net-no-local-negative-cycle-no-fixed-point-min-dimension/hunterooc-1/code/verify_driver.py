#!/usr/bin/env python3
"""Candidate verification round 2 driver (Scout-written).

Modes:
  controls                 Ruet12 cgtest SAT + 66 mutations UNSAT + candidate solve() retains Ruet
  gen N M                  dump candidate batches(n,m) columns to cols_N_M.npy (uint16, shape (count,n))
  sample N M COUNT         time scalar solve() and cgtest on first COUNT dumped columns
  run MODE N M PART PARTS  MODE=scalar|fable; process contiguous slice PART/PARTS of dumped columns;
                           append ledger.jsonl; write survivors_MODE_N_M_PART.json
Column format: adjacency masks, nonsinks first (k=n-m), as yielded by candidate batches(): N[:,j].
"""
import sys, os, time, json, importlib.util
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LEDGER = os.path.join(HERE, 'ledger.jsonl')

def log(ev):
    ev['ts'] = time.time()
    with open(LEDGER, 'a') as f:
        f.write(json.dumps(ev) + '\n')
    print(json.dumps(ev), flush=True)

def load_candidate():
    path = os.path.join(HERE, 'moist_run.py')
    spec = importlib.util.spec_from_file_location('candidate', path)
    cand = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cand)
    return cand

def controls():
    import random
    sys.path.insert(0, HERE)
    from cgtest import column_test, local_negative_cycle, bitsof
    from core import local_negative_cycle_bruteforce, fixed_points
    # cycle finder vs brute force (Fable's control, rerun)
    rng = random.Random(5); agree = pos = 0
    for t in range(4000):
        n = rng.choice([3, 4, 5, 6]); P = []; N = []
        for i in range(n):
            ins = [j for j in range(n) if rng.random() < 0.35]
            p = set(j for j in ins if rng.random() < 0.5); P.append(p); N.append(set(ins) - p)
        mine = local_negative_cycle(n, [sorted(q) for q in P], [sorted(q) for q in N]) is not None
        ref = local_negative_cycle_bruteforce(n, P, N) is not None
        agree += (mine == ref); pos += ref
    log({'event': 'control_cyclefinder', 'agree': agree, 'of': 4000, 'with_cycle': pos})
    assert agree == 4000
    # Ruet12 structure via controls.py helpers (paths patched by copying logic inline import)
    import controls as ctl
    n, P, N = ctl.ruet()
    assert fixed_points(n, P, N) == 0
    assert local_negative_cycle(n, [sorted(q) for q in P], [sorted(q) for q in N]) is None
    anc, sinks, G, delta = ctl.conflict_structure(n, P, N)
    order = [v for v in range(n) if v not in sinks] + sinks
    inv = {v: i for i, v in enumerate(order)}; k = n - len(sinks)
    adj = [sum(1 << inv[y] for y in bitsof(G[v])) for v in order]
    dl = [sum(1 << inv[y] for y in bitsof(delta[v])) for v in order]
    t = time.time(); r = column_test(n, k, adj, 'WUDAC', want_model=True)
    log({'event': 'control_ruet_cgtest', 'result': r[0], 'cuts': r[1], 'sec': round(time.time()-t, 3),
         'model_eq_true_delta': r[2] == dl, 'sinks': sinks, 'k': k})
    assert r[0] == 'SAT'
    res = {'SAT': 0, 'UNSAT': 0}; cnt = 0; t = time.time()
    for u in range(n):
        for v in range(u + 1, n):
            a2 = list(adj); a2[u] ^= 1 << v; a2[v] ^= 1 << u
            res[column_test(n, k, a2, 'WUDAC')[0]] += 1; cnt += 1
    log({'event': 'control_ruet_mutations', 'count': cnt, 'res': res, 'sec': round(time.time()-t, 2)})
    assert cnt == 66 and res['SAT'] == 0
    # candidate's own control(): Ruet retained by solve() and advance()
    cand = load_candidate()
    cand.control()
    log({'event': 'control_candidate_ruet', 'result': 'retained'})
    # format cross-check: candidate ruet() graph vs Fable adj (same labelling? candidate: x,b,a blocks;
    # sinks are a-block indices 8..11, nonsinks 0..7 already first)
    g = cand.ruet()
    log({'event': 'control_format', 'candidate_ruet_degrees': [bin(x).count('1') for x in g],
         'fable_adj_degrees': [bin(x).count('1') for x in adj]})
    print('CONTROLS PASS')

def gen(n, m):
    cand = load_candidate()
    t0 = time.time(); chunks = []; cnt = 0
    for N, d in cand.batches(n, m):
        chunks.append(np.ascontiguousarray(N.T, dtype=np.uint16))
        cnt += N.shape[1]
        print('gen %d %d: %d cols %.0fs' % (n, m, cnt, time.time()-t0), flush=True)
    arr = np.concatenate(chunks, axis=0)
    out = os.path.join(HERE, 'cols_%d_%d.npy' % (n, m))
    np.save(out, arr)
    log({'event': 'gen_done', 'n': n, 'm': m, 'columns': int(arr.shape[0]),
         'sec': round(time.time()-t0, 1), 'file': out})

def load_cols(n, m):
    return np.load(os.path.join(HERE, 'cols_%d_%d.npy' % (n, m)), mmap_mode='r')

def sample(n, m, count):
    cand = load_candidate()
    from cgtest import column_test
    cols = load_cols(n, m); k = n - m
    sub = [list(map(int, cols[i])) for i in range(min(count, len(cols)))]
    t = time.time(); surv = sum(1 for g in sub if cand.solve(g, k, [0]*4)); ts = time.time()-t
    t = time.time(); survf = sum(1 for g in sub if column_test(n, k, g)[0] != 'UNSAT'); tf = time.time()-t
    log({'event': 'sample', 'n': n, 'm': m, 'count': len(sub),
         'scalar_sec': round(ts, 2), 'scalar_surv': surv,
         'fable_sec': round(tf, 2), 'fable_surv': survf,
         'scalar_ms_per_col': round(1000*ts/len(sub), 3),
         'fable_ms_per_col': round(1000*tf/len(sub), 3)})

def run(mode, n, m, part, parts):
    cols = load_cols(n, m); total = len(cols); k = n - m
    lo = total * part // parts; hi = total * (part + 1) // parts
    if mode == 'scalar':
        cand = load_candidate()
        test = lambda g: bool(cand.solve(g, k, [0]*4))
    else:
        from cgtest import column_test
        test = lambda g: column_test(n, k, g)[0] != 'UNSAT'
    t0 = time.time(); surv = []; done = 0
    for i in range(lo, hi):
        g = list(map(int, cols[i]))
        if test(g):
            surv.append(g)
        done += 1
        if done % 50000 == 0:
            print('%s %d %d part %d/%d: %d/%d surv %d %.0fs' %
                  (mode, n, m, part, parts, done, hi-lo, len(surv), time.time()-t0), flush=True)
    out = os.path.join(HERE, 'survivors_%s_%d_%d_%d.json' % (mode, n, m, part))
    json.dump({'mode': mode, 'n': n, 'm': m, 'part': part, 'parts': parts,
               'lo': lo, 'hi': hi, 'columns': hi-lo, 'survivors': surv}, open(out, 'w'))
    log({'event': 'run_done', 'mode': mode, 'n': n, 'm': m, 'part': part, 'parts': parts,
         'columns': hi-lo, 'survivors': len(surv), 'sec': round(time.time()-t0, 1)})

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'controls': controls()
    elif a[0] == 'gen': gen(int(a[1]), int(a[2]))
    elif a[0] == 'sample': sample(int(a[1]), int(a[2]), int(a[3]))
    elif a[0] == 'run': run(a[1], int(a[2]), int(a[3]), int(a[4]), int(a[5]))
    else: raise SystemExit('bad mode')
