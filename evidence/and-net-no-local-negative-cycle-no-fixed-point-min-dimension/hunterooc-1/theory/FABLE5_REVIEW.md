# Fable v5 adversarial review — unique instability route (2026-12-15)

Scope: NOTES_UI.md sections 1-2 (+5 beta), class counts k=4/k=5,
inducedness warning section 7. Independent reproduction:
code/fable5_repro.py (Python, k=3/4 + corpus), code/enum_ui.c +
code/fable5_k5.py (C enumerator cross-checked against Python at k=3/4,
then k=5); logs/fable5_repro.log, logs/fable5_k5.log,
logs/fable5_k5b.log, logs/fable5_variants_k4.log.
Solver UNSAT lines remain solver-reported, not checked proofs.

## Verdict summary

- UI derivation (section 1): PROVED, with two elided dependencies made
  explicit below (wider-class minimum; positive DAG for auxiliary
  equilibrium). This is ledger L10 (clamping) pushed to the reduced map.
- L8r (section 2): PROVED; the one-sentence justification is compressed
  to the point of looking wrong, reconstruction below. Elides
  no-negative-self-loop.
- Beta / common descendant (section 5): PROVED for a strict common
  positive descendant w not in {u,v}; boundary w=v needs one extra line
  (repairable); w=u is alpha, unproved (consistent with
  SOL5_FABLE4_REVIEW gap at z=u).
- Counts: REPRODUCED EXACTLY by independent code (table below),
  including labelled counts 96 / 25,680 and identity of the 285-class
  set with k5_min_classes.json under canonicalisation.
- Inducedness warning: CONFIRMED exactly (1,002/1,365), and every built
  map's wiring re-verified from scratch (0 failures). Logical scope
  assessment below.
- Consequence, solver-level: minimum counterexample at n<=11 needs
  core k>=6 (k=4: UI+L8r leaves Ruet seed only, swept UNSAT at 4+7;
  k=5: 285 classes swept UNSAT at 5+6; monotonicity in auxiliaries by
  dangling-aux padding, checked). Hypercycle proof is NOT needed for
  Sol's k=4 "2" or k=5 "134" numbers. k>=6 remains open on this route;
  MoistGavin [12,12] (audit/PR601_AUDIT.md) is a different route —
  note its k = #positive senders, NOT core size; do not conflate.

## 1. Unique instability at the reduced level: PROVED

Reconstruction. Minimum counterexample f (fewest genes, FP-free, no
local negative cycle), core gene i, b in {0,1}. Clamp x_i=b, delete i,
substitute into other rows. Local graph of clamped net at y is the
induced subgraph (delete vertex i) of f's local graph at (y,b): arcs
j->k, j,k != i, have identical other-literal satisfaction, except a row
whose i-literal is false at b becomes constant 0 with no arcs — matching
f, where that false literal kills all arcs into k. So clamped net has
no local negative cycle. It has n-1 genes; by minimality it has a fixed
point y. Then x=(y,b) is stable at every j != i, and f_i(x) != b (else
x is a fixed point of f). Auxiliaries stable at x sit at equilibrium
values for core state x_core (positive DAG, induction on topological
order: x_v = [S(v) subseteq x_core]); hence f_j(x) = g_j(x_core) for
core j, giving UI: x_i=b, g_i(x) != b, g_j(x)=x_j for core j != i.

Elisions / attack points, all repairable:
(a) Minimality scope. Clamped net may have constant rows, so "by
minimality" needs the wider class (constant rows allowed). Fable's
parenthetical is correct but is a lemma, not a remark: a wider-class
minimum counterexample has no constant row — delete a constant gene
(substitute its value; FP of smaller extends, local graphs induced,
size drops; n=1 constant has a fixed point). Hence wider and original
minima coincide in size, an original minimum is wider-minimum, and the
clamped net (one gene fewer) is not a wider counterexample. Same repair
as L3/L10 extended-net handling in REPORT.md.
(b) Auxiliary equilibrium uniqueness uses positive-arc DAG (L3, MIN
scope). Section 1 as written does not cite it; without L3 "the
equilibrium value" is not defined. In MIN scope fine.
(c) "No support-subsumption is used" is true of the UI derivation
itself (g defined by plug-in regardless of self-dependence). It is NOT
true of the classification pipeline: enumerating rows in (P*, M) form
uses subsumption (self-independence), P* = union of positive-parent
supports, g_i(all-ones)=0 (negative parent at all-ones equilibrium —
this is what excludes pure-conjunction rows; my first reproduction
attempt allowed them and got 14 k=4 UI classes instead of 9, ext/L8r
survivors unchanged), and P*-dependency acyclicity (j in P*_i, j != i
gives positive path j~>i) for the topological labelling
P*_i subseteq {j<i}, which hits every permutation class at least once.
All are previously proved (L3/L5/L14), but the audit trail should list
them; "two lemmas already in #246" understates the dependency set.
(d) UI is a MINIMUM-counterexample condition. Application to n<=11
exclusion goes through: witness at <=11 => minimum counterexample
d<=11 => its core map satisfies UI+L8r with m=d-k<=11-k auxiliaries;
sweep UNSAT at m=11-k plus dangling-aux padding (a=x_0: no outgoing
arcs, creates no FP/cycle, core map unchanged) covers smaller m.
Padding net need not be minimum; sweep imposes no minimality. Sound.

## 2. Reduced L8: PROVED (compressed)

L8 (MIN): core gene j has a negative outgoing arc j -| i. Target i is
core (auxiliaries have no negative inputs by definition) and i != j
(no negative self-loop, L12 — elided by Fable). Claim {j} in M_i.
Row i is nonzero (UI: g_i takes value 1 at the b=0 witness, 0 at b=1).
If j were in P*_i, g_i(x)=1 would require x_j=1 (P*) and x_j=0
(literal not-x_j in f_i, evaluated at equilibrium auxiliaries), so
g_i = 0, contradicting nonzero. That is the content of Fable's "A zero
row fails UI, so j is not in P*_i" — correct, badly compressed.
g_i(P*_i + {j}) = 0 since x_j=1 falsifies the literal; minimality of
{j} is automatic. Hence every core gene singleton-inhibits another
core gene. QED. No gap found.

## 5. Beta: PROVED with boundary caveat

Clamp w=0 (w strict common positive descendant of u,v; u -| v):
w unique unstable, f_w=1, positive parents of w equal 1 and stable
(no positive self-loop), backward induction along positive paths gives
u=v=1 stable, but f_v=1 contradicts literal not-x_u. Sound for
w not in {u,v}. As written it does not cover w=v (v is then the clamped
unstable gene, not stable); repair: clamp v=0, f_v=1, u=1 by ancestry,
literal not-x_u forces f_v=0, contradiction. w=u is exactly alpha
(one-negative cycle), not proved by clamping — Fable says so, agrees
with SOL5_FABLE4_REVIEW. Scope: MIN only.

## Reproduction (independent code)

Rows (nonzero, g_i(all-ones)=0, P* topo-restricted): k=4 [18,22,27,33],
k=5 [166,184,206,233,266] — match rows_c_k*.txt; Sol's ordered counts
[19,23,28,34]/[167,...,267] are these plus the zero row.
[calc: logs/fable5_repro.log]

| k | condition | labelled | classes | Fable |
|---|---|---|---|---|
| 3 | FP-free+UI | 2 | 1 | 1 (inverter ring) |
| 4 | FP-free+UI | 96 | 9 | 9 |
| 4 | + extension filter | — | 2 (Ruet; 003f,0f0f,5555,0c0c) | 2 |
| 4 | + L8r | 6 | 1 (Ruet seed, rows 000f,0055,1111,0303) | 1 |
| 5 | FP-free+UI+L8r | 25,680 | 285 (155 antitone) | 285 |
| 5 | + Sol singleton filter | — | 134 (4 antitone, 130 mixed) | 134 |
| 5 | + extension filter | — | 134 (removes nothing further) | same |

[calc: logs/fable5_repro.log, logs/fable5_k5.log, logs/fable5_k5b.log]
285-class set identical to k5_min_classes.json under canonicalisation;
sol/ext flags agree on all 285. Sweep records k5_134_m6_* +
k5_151_m6_*: 285 records, all UNSAT, F-set equals the 285 classes
(solver-reported; encoding not re-audited here). UI alone among the
8,769 k=4 classes leaves 9 [calc: logs/fable5_variants_k4.log],
consistent with the enumeration route.
Identity with Sol's actual 134-class list is NOT verified (no Sol list
in workspace): count and antitone/mixed split match, set identity is
inferred, not checked.

## 7. Inducedness warning: CONFIRMED, scope as follows

Corpus (lem_k3, lem_k4, lem_k4_m6, corpus_k4): 1,365 built records,
all unique (k,F); every wiring re-verified independently (reduced map
recomputed from P,N; brute-force local-negative-cycle check over all
states; positive acyclicity; auxiliaries positive-only): 0 failures.
3,365 not-built records (UNSAT within auxiliary bound — not proofs of
unrealizability). [calc: logs/fable5_k5b.log]

| filter | false rejections /1,365 built | rejects /3,365 not-built |
|---|---|---|
| Sol singleton | 0 | 1,059 |
| extension (D)+(I) | 0 | 3,004 |
| extension no (D) | 0 | 3,004 |
| extension no (I) | 1,002 | 3,309 |
| neither | 1,002 | 3,309 |

Exactly Fable's numbers. (D) also never binds on the 8,769 k=4 classes
(no-D leaves 792, same as D+I); no-(I) leaves 6 classes there, all with
a zero row (UI kills them anyway) — so dropping (I) does not by itself
reproduce Sol's 2. [calc: logs/fable5_variants_k4.log]

Assessment. Built maps are realizable cycle-free nets with no
fixed-point requirement, so no-(I) is unsound as a general
unrealizability filter, decisively. What this does and does not show
about Sol's hypercycle: it does not refute a filter whose scope is
minimum counterexamples (corpus maps are not FP-free, let alone
minimum), and it does not refute a general filter that is not a
superset of no-(I) rejections. It does show the natural strengthening
of LEMMA_EXT (relax inducedness) is false in general, so any
stronger-than-extension filter must either (i) carry minimality
hypotheses and be audited through them — UI+L8r already collapse
k=4 to 1 and k=5 to 285 without it — or (ii) be a genuinely different
general argument that passes filter_harness.py on the built corpus
(0 false rejections is a hard gate). Fable's phrasing ("can only be
true for minimum counterexamples, and must be audited through the
minimality lemmas it uses") is correct with that precision.

## Residual risks / open

- k>=6 core at n<=11: open on this route (any-core-map search timed
  out, Fable section 4). UI+L8r enumeration at k=6 not attempted here.
- All sweep UNSATs solver-reported; no certificates. A filing-grade
  version needs the sandbox-shaped re-derivation (see filing gate,
  exact arm) or proof logging.
- Enumeration completeness rests on L3/L5/L14 row-form lemmas as noted
  in 1(c); those are proved/reviewed, not re-proved here.
- Alpha (one-negative cycle) still unproved; beta boundary w=u is
  exactly alpha. Nothing in the k=4/k=5 collapse uses alpha.
