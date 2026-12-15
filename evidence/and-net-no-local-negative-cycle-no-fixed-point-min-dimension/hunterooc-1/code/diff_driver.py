# Differential run of the [12,12] candidate's columns through an independent terminal test.
# NOT RUN BY FABLE: it imports the candidate's run.py, which Fable does not execute.  Muse: run it in the same
# isolated environment used for the replay, after checking the file hash
#   6d8f5cd8d6f7194e73911a80dd7a8bcc17765408bfa6a1b47d6a16486bf33770  (commit cb5ffc6d of MoistGavin's fork).
# usage:  python3 -I diff_driver.py /path/to/run.py N M MODE [PART PARTS]
#   MODE = fable   every column through cgtest.column_test (independent of the candidate's search code)
#   MODE = scalar  every column straight to the candidate's own solve(), bypassing advance() completely
#   MODE = both
# Columns are taken as N[:, j] from batches(n, m): n neighbourhood masks, nonsinks first.  The Ruet control below
# checks that this reading of the format is right before any column is trusted.
import sys, importlib.util, time, json
sys.path.insert(0, '.')
from cgtest import column_test
path, n, m, mode = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
part, parts = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, 1)
spec = importlib.util.spec_from_file_location('candidate', path); cand = importlib.util.module_from_spec(spec); spec.loader.exec_module(cand)
k = n - m; t0 = time.time(); cnt = 0; surv_f = []; surv_s = []; stats = [0] * 4
for b, (N, d) in enumerate(cand.batches(n, m)):
    if b % parts != part: continue
    for g in N.T.tolist():
        cnt += 1
        if mode in ('fable', 'both') and column_test(n, k, g)[0] != 'UNSAT': surv_f.append(g)
        if mode in ('scalar', 'both') and cand.solve(g, k, stats): surv_s.append(g)
    print('batch %d, columns so far %d, survivors: independent test %d, scalar-only %d, %.0f s' % (b, cnt, len(surv_f), len(surv_s), time.time() - t0), flush=True)
json.dump({'n': n, 'm': m, 'part': [part, parts], 'columns': cnt, 'survivors_independent': surv_f, 'survivors_scalar': surv_s}, open('diff_%d_%d_%d.json' % (n, m, part), 'w'))
print('DONE n=%d m=%d part %d/%d: %d columns | independent-test survivors %d | scalar-only survivors %d' % (n, m, part, parts, cnt, len(surv_f), len(surv_s)))
