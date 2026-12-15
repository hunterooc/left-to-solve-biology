# REPORT — arm-manifold (core/auxiliary equilibrium-manifold synthesis)

Status: milestone 1 (characterisation + positive controls + first searches).
No witness yet. No filings.

## Verified foundations

1. **Delocalizing-triple characterisation** (Sol, verified here): a negative
   simple cycle of the global signed digraph is local at some state iff it
   has no delocalizing triple. Brute force: 6,000 random nets (n=2..7,
   densities 0.25–1.0, self-loops allowed), 431,330 negative simple cycles
   checked individually, two independent checkers (bitmask double-cover;
   naive flip + cycle enumeration) agree on (a)/(b) on a 1,200-net subset.
   Log line: `checker A/B agreement: OK; delocalizing characterisation: OK`
   (logs/verify_characterisation.log).
2. **Ruet's 12** (explicit form per SOL_READ): both checkers pass (a)+(b);
   32 negative simple cycles, 0 undelocalized; equilibrium manifold reduces
   to seed f_i = ¬x_{i-1} ∧ ¬x_{i-2} on all 16 core states. Seed alone:
   no fixed point, 9 bad states.
3. **Encoding tests**: evaluation layer vs direct simulation (seed + free
   phases); cycle-clause validity 99,534 checks / falsification 11,409
   checks on random family nets; walk simplification 20,000 cases
   (logs/test_encoding.log). Template encoding: Ruet admitted exactly by
   singleton template k=4,m=8 supports {0},{1},{2},{3},{0},{1},{2},{3};
   random template models simulate correctly (logs/test_template.log).
4. **Positive control (assumptions)**: n=12,k=4,seed manifold encoding under
   Ruet arc assumptions SAT at iteration 1, extracted net == Ruet exactly
   (logs/control_assumptions.log).

## Positive-DAG theorem — verified (my proof)

Claim (Sol): in a minimum-dimensional counterexample, positive arcs are
acyclic. Proof: suppose positive directed cycle C. Let Z be the closure of
C under "has a positive input in Z". Face x_Z=0 is invariant (each i∈Z has
a positive input in Z, so f_i=0 on the face). Remaining coordinates R have
no positive inputs from Z; negative inputs from Z are satisfied literals
and drop out, so restriction g to R is a genuine and-net. If R empty,
0 is a fixed point, contradicting (a). (a) for g: a fixed point of g lifts
to one of f. (b) for g: active R→R arcs at a lifted state (0_Z,y) are
identical to g's at y (false-literal masks agree, since Z-literals into R
are all true), so a local negative cycle of g would be one of f. Hence g
is a smaller counterexample, contradicting minimality. ∎ (Includes
positive self-loops: none in a minimum counterexample.)

Consequence: core = {vertices with ≥1 negative input}, auxiliaries have
positive-only inputs, aux equilibrium given core is unique (positive DAG
topological order), each aux = AND of its core support mask (possibly
empty = constant 1; kept in template enumeration for safety).

## Exhaustiveness semantics — which UNSAT means what

- **Manifold family, free phase, (n,k)**: core labelled first, aux in
  topological order, aux inputs from core+earlier aux (any sign — superset
  of decomposition form), core inputs unrestricted. Contains every minimum
  counterexample with core size k up to relabelling, EXCEPT negative
  self-loops are currently forbidden in this encoding. UNSAT here (once
  neg-self-loops allowed) = no minimum counterexample of dimension n with
  core size k. **Exhaustive-by-decomposition**, conditional on the theorem
  above. Current portfolio runs use arc bounds/prune/seed phase, so their
  UNSAT (if any) would be **family-only**; they are witness searches.
- **Seed phase**: reduced map fixed to Ruet seed. Family-only, always.
- **Support templates (template.py)**: aux positive-only, support masks
  fixed, negative self-loops allowed, no arc bound, no prune. UNSAT for a
  template = no minimum counterexample with that support multiset and core
  size k. UNSAT over all templates of a cell (n,k) = no minimum
  counterexample of dimension n with core size k.
  **Exhaustive-by-decomposition** for the cell. Singleton class = subset of
  templates; UNSAT there rules out singleton-support minima only.
  Aux ordering by nondecreasing |support| is WLOG (arc s→t implies
  S_s ⊆ S_t; order by size then topological order). Template representatives
  up to core permutation: singleton n=11,k=4: 11 patterns (120 labelled
  distributions); all supports n=11,k=4: 9,343 representatives (116,280
  nonempty-support multisets labelled; empty mask included here).
- UNSAT at n=11 for ALL k would show d≠11 (not d≥12 alone; needs smaller n
  cells or known lower bounds). k=0 impossible (monotone); k=1 included in
  search rather than relying on Sol's sketched exclusion.

## Search status

**Singleton cell (n=11,k=4) COMPLETE: all 11 templates UNSAT**
(results/tpl11sing_templates.jsonl on oracle; 5,749–7,716 CEGAR iterations,
109.8–149.8 s per template). No minimum counterexample at n=11 with core
size 4 and all-singleton supports — Ruet does not compress by dropping one
auxiliary within this class. Caveat: learned clauses were not checkpointed
for these runs; UNSAT is solver-reported with valid-by-construction cycle
clauses, not yet a checkable certificate (rerun with clause logging +
DRAT if this cell is ever cited as a lower-bound component).

Oracle portfolio (tmux, checkpointed learned clauses, budgets 6–12h):
pc12strong (n=12 seed, eager≤4, arc≤26, learn-all), n11seedd (n=11 seed,
eager≤5, arc≤24, prune, merged clauses), n11freea (n=11 free), n10seeda
(n=10 seed); weaker variants killed for core contention (load was 19/8).
Template shards tpl11s0/s1: singleton cell n=11,k=4, 11 templates,
2h/template budget.

Early behaviour (honest): global-cycle CEGAR churns. Manifold runs reached
~100k learned clauses / ~15k iterations in ~10 min with bad-state counts
still at cap; free phase learns slower per iteration than seed phase.
Template inner CEGAR ~45 iter/s, ~1.4 clauses/iter, no template resolved
yet. No witness, no UNSAT so far. CEGAR strength is the bottleneck;
candidates: eager cycles length 5–6, trap-subcube exclusions, symmetry
breaking (template stabiliser), negative phase hints, direct rank+colour
state encoding as alternative formulation.

## Cells covered / planned

Covered (running): (12,4) seed control-free; (11,4) seed+free family;
(10,4) seed family; (11,4) singleton templates.
Planned order: singleton (10,4); multisupport (11,4) [9,343 reps];
(11,5), (11,3), (11,2), (11,6+); exhaustive free-phase cells with
neg-self-loops allowed as cross-check.

## Update 2026-12-15 ~02:20 UTC (milestone 2 in progress)

### Theory-arm flags absorbed
- Core k=2 excluded at every n=6..12 (arm-theory target 2; solver UNSAT,
  not yet proof-logged, conditional on L3/L10). No k=2 shards will be run.
- Label conventions: template encoding imposes core-first labelling ONLY.
  No positive-DAG label order (core positive arcs unrestricted — superset),
  no external-blocker anchor. Conventions are not co-imposed.
- k is literal core size: no unary sign normalization is imposed anywhere
  in template/manifold encodings, so k does not shift under L9.
- L8 (all-positive-output aux elimination) is OPEN and is not used for
  any UNSAT/exclusion here. Aux support exactness is by construction.

### Singleton (10,4) COMPLETE
All 9 templates UNSAT (results/tpl10sing_templates.jsonl; 2,942–3,662
iterations, 48.8–65.2 s per template). Semantics: no minimum
counterexample at n=10 with core size 4 and all-singleton supports.
Solver-reported, clauses not checkpointed — not yet a certificate
(certify_cell.py can rerun if cited).

### Negative self-loops in manifold free phase
encoding.py now takes allow_neg_self_loops (default False, preserving
variable numbering/checkpoint compatibility of earlier runs). With True:
q_ii variables on core vertices + eager length-1 cycle clauses [-q_ii]
(undelocalizable, arm-theory L12). A free-phase UNSAT with this flag, no
arc bound and no prune is exhaustive-by-decomposition for (n,k).
Tests: test_neg_self_loops PASS (eager units present; evaluation vs
simulation incl. self-loops). The killed n11freea run was family-only
(arc-bound 26, pre-flag encoding; 49,960 iterations / 97,212 learned /
bad_states at cap 256 at kill) — its checkpoint is preserved on oracle
but no UNSAT claim attaches to it.

### Certificate pipeline
code/certify_cell.py + code/validate_template_cuts.py: per template,
CEGAR rerun with learned-clause checkpointing, independent cut
validation (learned + eager), DIMACS export (base+eager+learned),
static proof-producing re-solve (PySAT CaDiCaL with_proof -> DRAT),
drat-trim verification + LRAT conversion (tools_bin/, built from
parent tools/drat-trim source), sha256 manifest. Rerun of singleton
(11,4) in progress locally.

### Coverage table (n, k, support-class, status, certificate?)
k = literal core size. "Exhaustive" = exhaustive-by-decomposition for
that cell/class conditional on positive-DAG theorem + encoding.
Exact arm owns general pos-DAG search (its wave2 "k" is row-0 negative
count, a different quantity — no duplication with core-k cells).
Theory arm owns k=2 exclusion + lemmas.

| n | k | class | status | certificate |
|---|---|---|---|---|
| 11 | 2 | all | excluded by arm-theory (solver UNSAT, conditional) | no |
| 11 | 3 | singleton (10 tpl) | running oracle tpl11k3 | no |
| 11 | 3 | multisupport | queued after singleton sweep | no |
| 11 | 4 | singleton (11 tpl) | CLOSED 11/11 UNSAT | cert rerun in progress |
| 11 | 4 | multisupport (9,343 tpl) | running oracle tpl11a0-3, 91 done at 02:16 UTC incl. 11 seeded singleton | no |
| 11 | 5 | singleton (10 tpl) | running oracle tpl11k5 | no |
| 11 | 6 | singleton (7 tpl) | running oracle tpl11k6 | no |
| 11 | 7..10 | singleton | queued (5,3,2,1 tpl) | no |
| 11 | 7..10 | multisupport | queued; expect hard as k->n | no |
| 11 | 11 | — (m=0) | exact arm general search, not template | no |
| 10 | 3 | singleton (8 tpl) | queued after n=11 singleton sweep | no |
| 10 | 4 | singleton (9 tpl) | CLOSED 9/9 UNSAT | no (rerun available) |
| 10 | 4 | multisupport | queued | no |
| 10 | 5..9 | singleton/multisupport | queued | no |
| 12 | 4 | singleton seed template | positive control: Ruet admitted exactly | n/a |

Queue order: finish singleton n=11 k=3,5,6,7,8,9,10 as slots free;
multisupport (11,4) continues on 4 shards throughout; then singleton
n=10 remaining k; multisupport cells by increasing k thereafter.

### Singleton (11,3) COMPLETE; cert pipeline proven on tpl0
All 10 templates UNSAT (results/tpl11k3sing_templates.jsonl; 1,793–2,457
iterations, 35.3–50.5 s each). Semantics: no minimum counterexample at
n=11, core size 3, all-singleton supports. Solver-reported, no certificate
yet. Singleton (11,7) launched in the freed slot; (11,5)/(11,6) first
templates still running past 12,800/8,000 iterations (k>=5 materially
harder than k<=4) — timeouts at 7,200 s/template would be recorded as
timeout, not UNSAT.
Cert rerun moved to oracle (tmux cert11k4; local duplicate killed).
Template 0 ([1,1,1,1,1,1,1]) certified: CEGAR reproduced original run
exactly (7,716 iterations, 9,638 learned); invalid learned/eager cuts
0/0 (9,638 learned, 2,192 eager); CNF 459 vars / 14,014 clauses; static
solve 8.09 s; DRAT 121,042 lines; drat-trim `s VERIFIED` in 3.86 s;
LRAT 19,423,227 bytes. Bundle on oracle
~/and-net-manifold/results/cert_tpl11sing_k4/ (~59 MB/template;
manifest.jsonl carries sha256 per file). Remaining 10 templates running
sequentially, ~191 s/template under current load.
Multisupport (11,4): 150/9,343 at 02:23 UTC; rate slowing as max
support size grows (early empty/singleton-heavy templates were fastest).
No witness anywhere; no SAT template yet.

### Fable round 2 queue changes (2026-12-14 ~20:40 CST)
- Seed-phase k=4 (all 11 four-gene seeds UNSAT at n=11) and k=3 seed
  UNSAT at 11 per Fable: not duplicated here. Our singleton (11,3)
  closure is a different slice (support-restricted, any reduced map).
- Five-gene seed sweep: 576 FP-free all-negative seeds up to iso
  [calc: seed_sweep.py enumeration, 33.0 s on oracle]. At Fable's
  4-gene rate (15-45 s/seed) that is 2.4-7.2 core-hours IF our encoding
  matches his speed — it does not yet: our aux-positive seed control
  at n=12 timed out at 180 s locally (1,387 iterations) vs his 1 s
  witness. Encoding/config gap must close before the sweep launches.
  Generalized seed_neg + aux_positive_only added to encoding.py;
  regression found+fixed: _and_gate w-clauses with missing q var
  (spurious violation witness allowed constant-1 aux chain to evaluate
  0; fixed-point-despite-seed encoding error caught by checker).
  Theory arm's seed_sat (Ruet-expansion cost template) is complementary,
  not duplication.
- Unaided-12 controls running on oracle (tmux ctl12, 300 s each):
  template Ruet supports; manifold seed aux-positive; manifold free;
  manifold free aux-positive. Template encoding admits Ruet exactly
  (assumptions control), but unaided SAT-finding is unproven — results
  pending. Free-phase UNSAT trust rests on encoding tests + cut
  validation, not on SAT-finding speed; a failed control would still
  block seed-sweep efficiency claims.
- n=10 closures elevated (queued filings claim d>=9; a filing needs
  10): singleton (10,5) launched; singleton (11,6)/(11,7) killed
  (first templates unresolved at 33,500/12,500 iterations, no
  checkpoint — sunk) to free slots. Queue: seed sweep k=5 m=6 (n=11)
  and m=5 (n=10) once control/config fixed; singleton n=10 k=3,6,7,8,9;
  multisupport (10,4); then n=11 k>=6 singleton revisit.

### Certificate cell CLOSED; unaided-12 controls; seed sweep launched
- Singleton (11,4) certificate rerun COMPLETE 11/11: every template
  CEGAR reproduced original iterations/learned exactly; invalid cuts
  0 learned + 0 eager per template; drat-trim `s VERIFIED` all 11;
  LRAT 14.7-19.4 MB/template; bundle 499 MB on oracle
  ~/and-net-manifold/results/cert_tpl11sing_k4/, manifest copied local
  (results/cert_tpl11sing_k4/manifest.jsonl, sha256 per file).
  tpl0 LRAT also independently checked: `c VERIFIED` lrat-check 0.98 s.
  Semantics: citable lower-bound component — no minimum counterexample
  at n=11, core 4, singleton supports, conditional on decomposition
  theorem + encoding correctness. Not a dimension exclusion alone.
- Unaided-12 controls (oracle, 300 s budgets): template Ruet supports
  WITNESS 68.5 s verified; manifold seed aux-positive WITNESS 223.4 s
  verified; manifold free / free-auxpos pending at write time.
- Fable-engine adaptation (code/fable_manifold.py): seed 4+8 WITNESS
  8.9 s, seed 4+7 UNSAT 21.7 s (his 1 s / 28 s unloaded) — engine
  validated. Five-gene sweep launched oracle tmux seed5: k=5 m=6
  (n=11) then m=5 (n=10), 576 seeds, 900 s/seed budget, fable engine;
  first seeds UNSAT in ~2.7 s each. Family-only semantics.
- Coverage now: singleton closed (11,3) 10/10, (11,4) 11/11 certified,
  (10,4) 9/9; running multisupport (11,4) 347/9,343 at 02:47 UTC,
  singleton (11,5) 3/10, singleton (10,5) 2/7, seed5 sweep.
  No witness at n<=11 anywhere in this arm.

### Sol round 3: prefilter result, queue reorder, coverage
- Prefilter (code/prefilter_templates.py) over all 9,343 (11,4)
  templates: stage A (reduced-map truth-table feasibility) survivors
  9,343/9,343; stage B (+L8 every-aux-inhibits-core, core neg-outgoing,
  support-subsumption incl. singleton-own-core ban; conditional)
  9,343/9,343; stage C (+nonempty supports, core neg-parent, rows
  vanish at all-ones, self-independence; conditional) 6,093/9,343 —
  exactly the nonempty-support templates. Feasibility prefiltering
  eliminates nothing beyond empty-support exclusion (constant aux,
  unconditional MIN). Survivors group into 40 distinct minimal-support
  sets; size profiles dominated by (1,1,2,2,2,3,3)-type.
- Multisupport shards restarted with --skip-empty-support (resume from
  results file; 577 done at restart, 411 of them empty-support, all
  UNSAT). Remaining nonempty (11,4): 5,927 templates.
- COVERAGE.md written (orbit coverage argument; all-core-perm quotient
  valid only because no reduced map/anchor is fixed; conditional cuts
  NOT imposed in template encoding) and copied into the oracle cert
  bundle.
- Queue reordered to k=4/k=5 at n=10/11 (k=3 stopped in this arm —
  theory column + conditional k>=4; k=6/7 singleton killed earlier):
  multisupport (11,4) x4 shards, singleton (11,5) 6/10, seed5 sweep
  m=6 306/576 UNSAT then m=5, multisupport (10,4) launched
  (3,250 representatives, skip-empty). Singleton (10,5) CLOSED 7/7
  UNSAT (12,514-14,895 iterations, 133-157 s each).
- Unaided-12 controls final: template witness 68.5 s PASS; manifold
  seed auxpos witness 223.4 s PASS; manifold free timeout 300 s;
  manifold free-auxpos timeout 300 s (6,401 iterations). Free-phase
  SAT-finding is weak (matches Fable); template/seed encodings that
  carry our cell closures pass unaided controls. Free-phase UNSAT, if
  ever claimed, must rest on encoding tests + cut validation +
  certificate, not control performance.

### Structural cuts implemented + shards restarted (2026-12-15 ~03:20 UTC)
Arm-theory validated L8 (proved, general) + support-subsumption/k>=4
(L14, adversarially reviewed). Implemented in template.py behind
structural_cuts flag (default off; certified (11,4) singleton encoding
unchanged): L8 clause OR_{i<k,i!=u} q(u,i) per vertex; subsumption
clause per aux t / core i in S_t. A/B local (logs/ab_structural_cuts.log,
iterations comparable, local elapsed inflated): Ruet control k=4 m=8
singleton x2 with cuts = witness (595 iters) PASS; multisupport samples
[1,1,2,4,3,9,10] 1345->196 iters, learned 2283->497; [1,1,2,4,3,5,10]
1142->170 iters, learned 2083->518. ~6.8x iteration cut. Remaining A/B
samples killed (2 samples + control sufficient).
Oracle shards restarted with --structural-cuts (code sha256 verified
after sync; resume from results files): tpl11a0-3 multisupport (11,4),
tpl10a0 multisupport (10,4), tpl11k5 singleton (11,5). seed5 unchanged
(different encoding). Progress at 03:18 UTC: tpl11all 805/9,343 records
(411 empty-support skipped-by-exclusion + ~394 nonempty done of 6,093;
81 with cuts), tpl10all 46, seed5m6 453/576. No witness/encoding_error.
Semantics: cuts are proved MIN-necessary conditions, so UNSAT with cuts
remains exhaustive-by-decomposition for the cell, now additionally
conditional on L8/L14 (both proved; independent review of L3/L7/L8/L10
still owed per arm-theory before certified lower-bound claim).

### Certificate size vs verifier limits — filing shape problem
Verifier contract (arm-theory, confirmed from problem page): 1 MB total
submission, Python 3.12+NumPy+mpmath, 10 min / 1 core / 2 GB sandbox
re-run; DRAT/LRAT via cake_lpr allowed within limit. Singleton (11,4)
bundle: 499 MB raw. Per template tpl0: LRAT 19,423,227 B raw,
2,037,916 gz, 1,273,432 xz; DRAT 29.2 MB raw / 1.59 MB xz; CNF 4.9 MB
raw / 128 KB xz; learned cuts 5.7 MB raw / 116 KB xz. Even xz, one
template's LRAT alone exceeds the 1 MB total submission; the 11-template
cell is ~14 MB xz. Compression cannot bridge this. Filing shape must be
a re-derivation program (<=1 MB) that re-runs the exclusion inside the
sandbox in 10 min, like queued filings #51/#168/#246 — not a proof
bundle. Baseline singleton (11,4) re-derivation: 11 templates x
110-150 s = 20-27 min single-core, too slow; structural cuts (~6.8x
fewer iterations) may bring a cell re-derivation inside 10 min — measure
per-cell re-derivation time with cuts before any filing design.
Certificate bundles remain audit artifacts, not submission artifacts.
Cert reruns for (10,4)/(10,5)/(11,5) singleton deferred until shard
slots free; priority is cuts-on re-derivation timing.

### Fable round 3 class sweep validated + launched (2026-12-15 ~03:40 UTC)
Validation (validate_fable/): class enumeration independently reproduced
exactly — 34 rows/gene, 212,014 labelled FP-free maps, 8,990 classes,
set-equal to k4_classes.json (sha256 3c9df2f5...), orbit sizes 4-24.
Encoding audit vs COVERAGE.md: aux positive-only from earlier slots,
>=1 input (empty support excluded), core each >=1 negative input, neg
self-loop excluded (L12), reduced map fixed per class, cycle cuts =
delocalizing-triple clauses (bad_cycles enumerates undelocalized
negative cycles with consistent off-cycle requirements). Any template
wiring is a model (support-sorted aux order valid); any model has some
support multiset + self-independent FP-free reduced map (L14) in list.
Membership: 40,000 random decomposition nets, 96 FP-free+self-independent
reduced maps, 96/96 in class list. Positive control: Ruet class
(51,1285,85,771) in list; m=8 (n=12) SAT witness 8.1s verified
check_bitmask ok; m=6 UNSAT 69.8s; m=7 TIMEOUT at 300s locally
(Ruet class is hard; per-class budget must exceed Fable's 120s example
and TIMEOUT must retry — his k4sweep treated TIMEOUT as done, fixed in
class_sweep/sweep.py). Coverage equivalence: class sweep UNSAT at m
=> no min counterexample (n=4+m,k=4), conditional on L3/L5/L14 +
encoding; strictly stronger than multisupport template cell (covers all
9,343 templates + all reduced maps simultaneously).
Decision: multisupport shards tpl11a0-3 + tpl10a0 KILLED (records
preserved: tpl11all 1,825, tpl10all 1,201 at kill). Launched oracle:
k4n11w0-5 (m=7, budget 900s/class, seeded Fable 468 UNSAT) +
k4n10w0-1 (m=6, budget 600s/class), class_sweep/ synced sha256-verified.
Singleton (11,5) COMPLETE 10/10 UNSAT; seed5 m=6 and m=5 both 576/576.
Re-derivation note: singleton (11,4) with cuts locally 7/11 templates
in ~984s (contention-inflated) — still >>10min sandbox for cell;
class sweep ~5 core-h also >> sandbox. Filing re-derivation needs
Sol-round-4 obstruction filters (51.6% classes excluded, 8,769 vs 8,990
reconciliation owed with arm-theory) + faster per-class encoding, or
certificate shape change. Not solved here.

### k=4 class sweep COMPLETE n=11 and n=10 (2026-12-15 ~04:25 UTC)
Unconditional (no obstruction-filter exclusions used): all 8,990 classes
UNSAT at m=7 (n=11) and m=6 (n=10), union verified on oracle:
`n11 unique 8990 UNSAT 8990 missing 0 extra 0`, same n10. No TIMEOUT,
no SAT. n=11 completion coordinated with Fable v4: his ext_m7 (752) +
anti30_m7 (30) seeded into repartitioned 8-worker sweep (done_seed=6248,
remaining 2,742) to avoid re-sweeping; antitone-30 not redone.
Semantics: no minimum counterexample with core k=4 at n=10 or n=11,
conditional on L3/L5/L14 + encoding (solver-reported, no certificates).
Hardest n=11 classes (sec, cuts): [13107,255,8874,3855] 44.56/40019;
[13107,255,8738,1799] 38.63/28710; [255,1285,85,771] 34.89/21918;
[3855,85,51,257] 34.27/21870; Ruet class [51,1285,85,771] 28.79/23263
(9th slowest). Same class hardest at n=10 (5.72s).
Next cell launched: k=4 n=9 (m=5) 8 workers k4n9w0-7, budget 600s/class.
k=5 prep in k5_prep/ (267 rows/gene reproduced; sweep_k5.py ready;
class list pending theory reconciliation — Sol 134/39 not reproducible
from row enumeration alone, labelled FP-free maps 174,925,797,379).
k=4 n=9 (m=5) sweep also COMPLETE: 8,990/8,990 UNSAT, 0 TIMEOUT/SAT
(oracle results/k4_n9_w*.jsonl). So k=4 minimum counterexample excluded
at n=9,10,11 unconditionally (modulo L3/L5/L14+encoding), solver-reported.

### k>=6 freecore queue launched (2026-12-15 ~08:03 UTC)
Fable v5 closes k=5 at n=11 (285 UI classes swept UNSAT, solver-reported,
theory review pending); frontier k>=6 at n=9,10,11. Using his
freecore.py/manifold.py search (flags ulas: unique-instability + L8 core
+ L8 all + strong [min indegree, aux positive-out, positive acyclicity,
common-descendant beta, core indegree symmetry]), copied to k6plus/ with
heartbeat every 1000 rounds only. Local controls: k4m8 SAT witness
rechecked [0 fixed, no bad cycle, brute None], k4m7 UNSAT 896 cuts
(matches Fable). Oracle tmux `k6plus`, 4 workers nice 10, budget
3600s/cell, ledger ~/and-net-manifold/k6plus/ledger.jsonl. Cells (15):
n=9: 6:3,7:2,8:1,9:0; n=10: 6:4,7:3,8:2,9:1,10:0;
n=11: 6:5,7:4,8:3,9:2,10:1,11:0. Fable timed out 270-500s on
6:3,7:2,8:1,9:0,6:5,7:4. Context: MoistGavin [12,12] candidate
audit-confirmed modulo Tonello + batched layer (arm-theory
audit/PR601_AUDIT.md) — this is independent confirmation / witness hunt;
no filing without Hunter. Any SAT witness exact-rechecked in runner.
Interim 2026-12-15 ~08:52 UTC: first cell done — 6:3 (n=9) UNSAT,
1410 rounds, 3358 cuts, 2330.4s contended (load ~11-12/8 cores)
[ledger line quoted in k6plus/ledger.jsonl on oracle]. Remaining n=9
cells progressing by heartbeat: 7:2 rounds=3000 cuts=7308 elapsed=2193;
8:1 rounds=3000 cuts=7948 elapsed=1714; 9:0 rounds=5000 cuts=13634
elapsed=2370; w0 moved to 10:0. No SAT/witness. Queue self-supervising
in tmux k6plus; harvest ledger.jsonl + w*.log when windows print DONE
(worst case ~4h wall at 3600s/cell under contention). Solver-reported,
conditional on UI+L8+strong lemmas (theory review pending).
