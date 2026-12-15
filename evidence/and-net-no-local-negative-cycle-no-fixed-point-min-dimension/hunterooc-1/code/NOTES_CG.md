# The [12,12] candidate: independent checks (Fable, 15 Dec, early morning)

Read, not run: Gavin Lewis's candidate (MoistGavin fork, commit cb5ffc6d, evidence/.../MoistGavin-1) and
bigdog69-lab's verification note (PR #601) with its pinned files (commit f343b196). Everything below is my own code.
Solver statements are CaDiCaL results, not checked proofs.

## 1. Where independent coverage stood
Cases are (variables n, positive sinks m). Columns = conflict graphs handed to the orientation search.
| n | m | candidate's columns | second implementation by bigdog69-lab |
|---|---|---|---|
| 9 | 3 | 101 | yes |
| 10 | 3 | 768 | yes |
| 10 | 4 | 40,902 | yes |
| 11 | 3 | 11,215 | yes |
| 11 | 4 | 763,331 | no |
| 11 | 5 | 9,464,061 | no |
The last two rows hold 10,227,392 of the 10,280,378 columns (99.5%). m = 5 has never been generated twice.

## 2. A third implementation with a different terminal test (cgtest.py)
One column in, SAT/UNSAT out. Unknowns: the direction relation Delta on the conflict graph. Rules, each taken from
the mathematics of the candidate's README and re-derived by me before use:
* W: every nonempty independent set T has a vertex x with {} != N(x)&T inside Delta(x);
* U: every sink has a maximal independent set where it is the only enabled outsider;
* D: no opposite arrows; at least two neighbours of x are not targets of x;
* A: every nonsink p has a sink s with N(p) strictly inside N(s), N(p)&Delta(s) empty, and no p -> j -> s;
* C: the saturated network (P_Delta, B_Delta) has no local negative cycle. Checked lazily: all 2^n states at once
  with bit-parallel reachability on the doubled graph; a found cycle becomes a clause over arc/literal presence.
Not used: the two-step rule, the degree-three rule, the triangle rule, the batched layer, the descendant masks d.
Validation:
* cycle finder against brute force on 4,000 random and-nets: 4,000 agree (3,004 with a cycle);
* the true Delta of the 12-variable example, computed from the network, passes each rule separately and together;
* its conflict graph is retained (SAT); all 66 single-edge mutations of that graph are rejected.

## 3. My own generator (gen.py) and what it excludes
Conditions used: every vertex has degree >= 3; every nonsink has a sink strictly above it by neighbourhood inclusion.
No further sieve of the candidate, and only crude symmetry reduction, so it produces many more columns.
| n | m | my columns | survivors | time |
|---|---|---|---|---|
| 9 | 3 | 3,615 | 0 | 2 s |
| 10 | 3 | 54,572 | 0 | 42 s |
| 11 | 3 | 1,052,753 | 0 | 1,159 s |
| 10 | 4 | 1,545,617 | 0 | 1,525 s over two processes |
So n = 9 and n = 10 are excluded by code that shares nothing with the candidate's program, and (11,3) as well.
The cycle rule C matters: 0 cuts at (9,3), 243 at (10,3), 12,659 at (11,3), 643,213 at (10,4).
The test costs about 1 ms per column. gen.py is too slow for (11,4) and (11,5) as written.

## 4. The five-variable premise (five.py)
Direct encoding: all n*2^n truth-table bits free, no fixed point, no negative directed cycle in any local graph.
* n = 2, 3, 4: UNSAT at once. n = 5: UNSAT in 317.5 s. So every Boolean network on at most five variables with no
  local negative cycle has a fixed point, which is the form the candidate needs.
* Control: n = 6 is SAT in 13 s; the model was rechecked by brute force (0 fixed points, 0 local negative cycles).
* One symmetry clause is used (some coordinate is unstable at state 0; call it coordinate 0).
A proof trace for an external checker was not produced.

## 5. The "one-negative-arc cycle" gap in the theory ledger
Claim: in a minimum counterexample there is no inhibition u -| v with v a strict positive ancestor of u.
Proof (it is the candidate's "no inhibition within L(x)"): clamp u to 0 and take the fixed point of the rest. There
u is the only unstable gene, so its row gives 1; every positive parent of u is 1 and stable, so its row gives 1, and
so on back to v. Every row on the path v -> ... -> u gives 1, so each of its literals is satisfied and each arc of
the path is active at this state. The row of v also gives 1, so the arc u -| v is active too. The cycle is therefore
a local negative cycle at that one state. The clamp argument was looking at values; the point is activity.

## 6. For Muse (diff_driver.py; the candidate is imported there, so it runs in Muse's sandbox, not mine)
1. scalar mode: every column of (11,4) and (11,5) straight to the candidate's own solve(), bypassing advance().
   If nothing survives, the batched layer is no longer part of the argument.
2. fable mode: the same columns through cgtest.column_test. About 1 ms per column, so about 3 core-hours in all.
3. Any survivor of 2 is not a counterexample: my rule set is weaker than the candidate's. Send it to me.

## 7. What all of this shares with the candidate
The conflict-graph lemmas (rules W, U, D, A, saturation), the bounds m >= 3 and n - m >= 6, and minimality.
An error in one of those would pass every check here.
