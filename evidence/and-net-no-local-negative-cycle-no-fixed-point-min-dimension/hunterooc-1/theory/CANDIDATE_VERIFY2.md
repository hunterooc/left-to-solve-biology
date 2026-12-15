# Candidate verification round 2 — soft cases (11,4), (11,5) (2026-12-15)

Scope: MoistGavin [12,12] candidate (commit cb5ffc6d, run.py sha256
6d8f5cd8...33770, verified on oracle before import). Prior state:
audit/PR601_AUDIT.md (replay complete, [12,12] modulo Tonello premise
+ batched advance() layer for (11,4)/(11,5)); Fable independent check
(fable_candidate_checks/NOTES_CG.md): own generator + cgtest terminal
test excluded (9,3),(10,3),(10,4),(11,3) with 0 survivors; (11,4)
763,331 and (11,5) 9,464,061 candidate columns not run. This round
runs Fable's two proposed attacks on exactly those columns. Solver
results, not checked proofs. No filing, no outreach.

Driver: verify2/verify_driver.py (Scout-written; columns dumped once
from candidate batches(), then sharded slices; ledger verify2/ledger
copied from oracle ~/and-net-verify2/ledger.jsonl). Oracle tmux
`verify2`, nice 10, 6 parallel workers.

## Controls (before any column trusted)
- cgtest cycle finder vs brute force: agree 4000/4000, 3004 with cycle
  [calc: ledger control_cyclefinder].
- Ruet12: 0 fixed points, no local negative cycle; cgtest WUDAC SAT
  (model found differs from true Delta — existence is the control);
  66/66 single-edge mutations UNSAT [calc: ledger
  control_ruet_cgtest, control_ruet_mutations].
- Candidate control(): Ruet retained by solve() and advance().
- Format: candidate ruet() degree sequence [4x8,7x4] equals Fable adj
  degree sequence — column reading (adjacency masks, nonsinks first)
  consistent [calc: ledger control_format].

## Column generation
- (11,4): 763,331 columns in 6.9 s — matches candidate count exactly.
- (11,5): 9,464,061 columns in 25.2 s — matches candidate count exactly.
Samples (first 3,000 each): scalar 0.05-0.06 ms/col, cgtest
1.94-2.12 ms/col, 0 survivors either [calc: ledger sample].
Queue: 13/13 jobs rc=0, oracle tmux verify2, ~5.2 h wall under
load 13/8 cores (cgtest far slower contended than Fable's 1 ms/col
estimate: fable (11,5) shards summed 67,181 core-s).

## Attack 1 — bypass (candidate columns -> candidate scalar solve())
advance() never called. Survivor = column escaping scalar search.
Result: (11,4) 763,331 columns, 0 survivors (225 core-s);
(11,5) 9,464,061 columns, 0 survivors (5,197 core-s over 2 shards)
[calc: verify2/ledger.jsonl run_done scalar]. The batched advance()
layer is therefore no longer part of the argument for either soft
case: every generated column is killed by the candidate's own scalar
search alone.

## Attack 2 — replace (candidate columns -> Fable cgtest WUDAC)
Independent terminal test; weaker rule set than candidate's, so a
survivor here is not a counterexample — it goes back to Fable.
Result: (11,4) 763,331 columns, 0 survivors (3,249 core-s, 2 shards);
(11,5) 9,464,061 columns, 0 survivors (67,181 core-s, 8 shards)
[calc: verify2/ledger.jsonl run_done fable]. No survivor to send
Fable. Combined with Fable's own-generator exclusions of
(9,3),(10,3),(10,4),(11,3), every case now has an independent
terminal-test exclusion; only (11,5) column generation remains
single-source (candidate batches()).

## Theory: NOTES_CG.md section 5 one-negative-arc closure
Claim: minimum counterexample has no inhibition u -| v with v a strict
positive ancestor of u (equivalently no one-negative global cycle;
the z=u boundary case left as GAP in SOL5_FABLE4_REVIEW.md (1)).

Verdict: PROVED, modulo the unique-instability/minimality lemma
(already proved, FABLE5_REVIEW.md) and positive-arc DAG. Fable's
activity argument is correct and does close the gap; the earlier
review tracked values only and missed that (b) applies at the clamped
state.

Proof check, step by step. Clamp x_u=0; UI gives a state y of the
remaining coordinates fixed by the clamped subsystem, u the only
possibly unstable gene. f_u(y,0)=1, else (y,0) is a fixed point of the
original, contradicting (a). Hence every literal in u's row is
satisfied at (y,0); in particular its positive parent on the path
v -> ... -> u has value 1. Each path vertex w != u is stable in the
clamped subsystem, so f_w = x_w; walking back, x_w=1 and f_w=1 for
every path vertex including v (path simple by positive DAG; v != u by
strictness). Now activity: an arc a->b is active at a state iff all
other literals of b's row are satisfied there (flipping a flips f_b).
For each path arc p->q: f_q=1, so all of q's literals are satisfied,
so p->q is active. For u -| v: f_v=1, all of v's literals satisfied,
including not-x_u since x_u=0; flipping u flips f_v, so u -| v is
active. Thus the whole cycle is active at the single state (y,0): a
local negative cycle, contradicting (b). QED.

Where the earlier gap analysis went wrong: it noted "clamp u=0 gives
ancestors=1, v=1, row v satisfied by not-x_u; no contradiction" —
true for values/(a), but the contradiction is with (b) via activity,
which that analysis never invoked. The computational search there
(FP-free + clamp-property nets with one-negative cycle, all with local
negative cycle) is consistent with, indeed predicted by, this proof.
Consequences previously conditional on alpha now stand: support of a
negative input never contains its target; |S| <= k-1; no full-core
support auxiliary. (Nothing in the k=4/k=5 collapse needed alpha;
this removes the last flagged gap in Sol round 5's lemma package
except the hypercycle definitions themselves.)

## Residual shared risk (unchanged)
All checks — candidate, bigdog69-lab, Fable, this round — share the
conflict-graph lemmas (W/U/D/A, saturation), m>=3, n-m>=6 (Tonello
premise, independently reproduced by Fable five.py UNSAT 318 s with
6-var SAT control), and minimality. An error there passes everything.
This round removes only the batched-layer and terminal-test
implementation risk for (11,4)/(11,5), plus (11,5) generation is
still single-source (candidate batches(); Fable's generator too slow
there) — column counts match the candidate README, but no second
generator has produced the (11,5) column set.
