# Unique instability at the reduced level (Fable, night of 14 Dec)

Everything here concerns a MINIMUM counterexample (fewest genes), in the normal form already used by PR #246.
Solver statements are CaDiCaL results, not checked proofs.

## 1. The condition (UI)
Lemma used by #246: clamp gene i to value b; the smaller net has no local negative cycle (its local graphs are
induced subgraphs), so by minimality it has a fixed point; in the full net that state has gene i as its only unstable
gene. (Constant rows are allowed in the smaller net; a minimum counterexample in that wider class has no constant row,
so the two minima coincide.)
Take i a CORE gene. Every auxiliary is stable in that state, so each sits at its equilibrium value for the core state
x; hence every core row evaluates to the reduced map g at x. So:

  UI: for every core gene i and b in {0,1} there is a core state x with x_i = b, g_i(x) != b, g_j(x) = x_j (j != i).

This is a condition on the reduced map alone. No obstruction lemma and no support-subsumption is used.

## 2. L8 at the reduced level (L8r)
L8 gives every core gene j a direct negative arc j -| i. A zero row fails UI, so j is not in P*_i, and therefore {j}
is a minimal inhibiting set of i. So every core gene is a single-gene inhibitor of some other core gene.

## 3. What the two conditions do to the classification
| core genes | fixed-point-free classes | + UI | + UI + L8r | + Sol's singleton obstruction |
|---|---|---|---|---|
| 3 | 8 | 1 (inverter ring) | 1 | 0 |
| 4 | 8,769 | 9 | 1 (Ruet's seed) | 1 |
| 5 | not enumerated | not reduced to classes (about 3e7 labelled) | 285 | 134 (4 all-antitone, 130 mixed) |
* k=4: my extension leaves 2 of the 9: Ruet's seed and the mixed map (003f, 0f0f, 5555, 0c0c), which fails L8r.
  That is Sol's reported "2, one killed by L8", obtained without his hypercycle proof.
* k=5: 134 / 4 / 130 equals Sol's reported classification, obtained from UI + L8r + the SINGLETON filter of his
  previous note (my extension removes nothing further here).
* Enumerator: enum5.c (12 s for k=5), cross-checked at k=4 against the Python route (same 9 classes).

## 4. Solver sweeps at 11 genes
* k=4: any core map, UI + core L8 imposed, 4 core + 7 auxiliaries: UNSAT in 17 s (6 s with the extra constraints).
  Control: 4 + 8 gives a 12-gene witness in 2 s (rechecked by brute force over 4,096 states).
* k=5: all 285 classes pinned, 5 core + 6 auxiliaries: all UNSAT (134 in 190 s, the other 151 in 202 s).
  The any-core-map search did not finish 5 + 6 in 300 s, so the class route is the working one at k=5.
* k>=6: any-core-map search with every constraint below timed out at 270-500 s for (6,5), (7,4) and for all of
  n = 9 with k = 6..9.  This is the exact-search regime, not the decomposition's.
Both conditions are monotone in the number of auxiliaries (a dangling auxiliary changes nothing), so UNSAT at
k + m covers k + fewer.

## 5. Sol's two new lemmas
* (beta) "the ends of a negative arc u -| v share no positive descendant w": follows from the clamping lemma.
  Clamp w to 0. In the resulting state w is the only unstable gene and f_w = 1, so every positive parent of w is 1 and
  stable, and walking back along positive paths gives u = 1 and v = 1 with v stable; but v stable at 1 needs u = 0.
* (alpha) "no cycle with exactly one negative arc": I could not derive it from clamping. Probe below.

## 6. Probes at 12 genes, Ruet's seed pinned (probes12.py)
Ask the solver for a 12-gene witness that VIOLATES a claim.
| claim | violating witness |
|---|---|
| no auxiliary depends on two or more core genes | none (UNSAT, 188 s) |
| every core gene has at least two single-gene copies | none (UNSAT, 75 s) |
| no one-negative-arc cycle (alpha) | none (UNSAT, 201 s) |
| every gene has a negative outgoing arc (L8, control) | none (UNSAT, 439 s) |

## 7. On LEMMA_EXT against any stronger hypercycle filter
variants.py, on 1,365 maps the solver built and 3,365 it could not (no fixed-point requirement):
* my extension: 0 false rejections; explains 3,004 of the 3,365.
* without condition (D) (paths may overlap): identical at k <= 4, so (D) never binds there.
* without condition (I): 1,002 of 1,365 built maps are falsely rejected.
So any filter that rejects more than LEMMA_EXT by relaxing (I) is false as a statement about cycle-free nets in
general; it can only be true for minimum counterexamples, and must be audited through the minimality lemmas it uses.
filter_harness.py runs any `rejected(F, k)` against this ground truth.

## 8. Untested
rstar.py: a version of the obstruction weakened by (beta). It would leave 226 of the 8,769 four-core classes and 67 of
the 134 five-core classes. Derived on paper only; nothing above depends on it.

## 9. Small correction
Sol's table gives 7,279 reduced row functions at k=6; its own formula with D_5 = 7,581 gives 8,635.
