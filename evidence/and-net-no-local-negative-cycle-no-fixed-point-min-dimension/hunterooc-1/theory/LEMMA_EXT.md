# Extended reduced-map obstruction (multi-gene supports)

Status: CONJECTURE with a proof sketch by Fable. Tested, not reviewed. For Sol / the theory arm to attack.

## Setting (same as Sol's generalized lemma)
And-net, positive arcs acyclic, every gene has an input. Core = genes with a negated input; the others are positive
conjunctions with equilibrium support S(v), a nonempty set of core genes (S(i) = {i} for a core gene). Assume no local
negative cycle, hence Sol's support-subsumption lemma and self-independent reduced rows g_i.

For a nonzero row i: P*_i is its least true assignment, and M_i is the set of minimal nonempty sets T, disjoint from
P*_i and not containing i, with g_i(P*_i + T) = 0 ("minimal inhibiting sets"). Sol's B_i is the singletons of M_i.

## Statement
The reduced map cannot come from such a net if there are distinct core genes c_0 => c_1 => ... => c_{L-1} => c_0
(L >= 2) and, for every step c_t => c_{t+1}, a carrier set A_t chosen as either
* positive step: row c_{t+1} nonzero, c_t in P* of c_{t+1}, A_t = P* of c_{t+1}; or
* negative step: row c_{t+1} true at zero, A_t = T for some T in M of c_{t+1} with c_t in T;
such that the number of negative steps is odd and
* (D) for t != t', the pair {c_t, c_t'} is not contained in A_t & A_t';
* (I) for every step t and every cycle gene c_s, a set T' in M of c_s lies inside A_t only if step t is negative,
  c_s is its target and T' = A_t.
Sol's filter is the case where every A_t is the single gene c_t.

## Proof sketch
Lift a negative step: row true at zero means no positive parents, so the supports of the negative parents of c_{t+1}
have the sets of M as their minimal elements; take w = the topologically earliest negative parent with support exactly
A_t, and a positive path c_t -> ... -> w whose nodes all have c_t in their support (so supports between {c_t} and A_t).
Lift a positive step the same way to a positive parent u of c_{t+1} with c_t in S(u).
(D) makes the lifted paths node-disjoint (a shared node would have both start genes in its support, inside both
carriers), so the lift is a simple cycle with an odd number of negative arcs.
A blocker needs a node l that is a positive parent of a cycle node (so S(l) inside some A_t) and a negative parent of a
core cycle gene c_s. Then some T' in M of c_s lies inside S(l) (directly, or through subsumption if c_s is in S(l)),
hence inside A_t. By (I): step t is negative, c_s is its target, T' = A_t, so S(l) = A_t exactly; l is then a
support-A_t inhibitor of c_{t+1} that feeds the path into w, so it precedes w. Contradiction with "earliest".

## Where I would attack it
1. (D) is only a sufficient condition for disjoint paths; check the lift when paths could be rerouted.
2. Positive steps with |P*| > 1 (Sol's version only allows a single gene there).
3. The subsumption step when the blocker's support contains its own target.
4. Zero rows: they cannot sit on the cycle, but they can be blockers' targets only as core cycle genes, so they are out.

## Evidence (solver, CaDiCaL; SAT witnesses rechecked from their wiring)
Drop "no fixed point", so that realizable maps exist and the filters have something to get wrong.
| test | accepted by both | rejected by Sol's filter | rejected only by the extension |
|---|---|---|---|
| k=3, all 320 maps with acyclic positive dependencies, <= 4 aux (17 UNSAT retried at <= 6) | 220 SAT, 16 UNSAT | 83 UNSAT | 1 UNSAT (the NAND triangle) |
| k=4, random sample, <= 4 aux | 69 SAT, 31 UNSAT | 60 UNSAT | 150 UNSAT |
| k=4, random sample, <= 6 aux | 257 SAT, 43 UNSAT | 300 UNSAT | 1,000 UNSAT |
The 16 unexplained k=3 maps have no row true at zero (some core gene must be a positive source), so they never occur
among fixed-point-free maps. The 43 unexplained k=4 maps are open: more auxiliaries, or a further pattern.

## Effect on the four-core fixed-point-free classes (8,769)
Sol's filter: 4,521 rejected, 4,248 left. Extension: 3,456 more rejected, 792 left.
All-antitone classes: 30 left by Sol's filter, 1 left by the extension (Ruet's seed).
Solver at 4 core + 7 auxiliaries (11 genes): all 792 UNSAT; in total 1,250 classes swept, all UNSAT.
Solver at 4 core + 8 auxiliaries (12 genes) on the 30 all-antitone classes: Ruet's seed SAT (witness rechecked),
28 UNSAT, 1 timeout at 150 s.
