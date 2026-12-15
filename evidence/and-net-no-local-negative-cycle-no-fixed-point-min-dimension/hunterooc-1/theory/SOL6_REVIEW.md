# Sol round 5 (SOL6) adversarial check — sections 3, 8, 9, 10 (2026-12-15)

Scope per parent: support-resource completeness (§8), singleton-group
factorization (§9), repeated-auxiliary lifted-walk test (§10.2).
Sol's code bundle is not in workspace (SOL6.html/txt only), so
code-level reproduction of 39->4 and the 4 residual cases was NOT
possible; checks below are proof-level + independent random tests
(verify2/sol6_attacks.py). Lower priority than candidate verification;
nothing here is load-bearing if MoistGavin [12,12] stands.

## Private hypercycle theorem (§3.3): proof checked, SOUND
Step-by-step: representation g_i = (AND P_i*) AND over H in H_i of
NAND(H) canonical; actual negative parent t with S(t)\P_i* = H exists
(minimality argument correct). Positive path j->i for j in P_i* and
j->t for j in H exist via support-of-positive-parent chains; aux
supports along paths inside envelope by support inclusion.
Earliest-parent: minimizing over residual class T_{i,H} (not exact
support) is the right quantifier, as §10.1 says. Requirement
consistency: contradiction needs w required 1 (positive literal in a
walk target row) and 0 (negative literal in a core row h; aux rows
are positive-only). Case h!=i: S(w) subset U_i (positive arc into aux
on path entering i, or into core i giving S(w) subset P_i* subset
U_i) => g_h(P_h* cup U_i)=0, contradicting privacy. Case h=i:
positive arc into core i or positive transition => S(w) subset P_i*,
contradicting g_i(P_i*)=1; positive arc into aux on negative path to
t => S(w) subset S(t) subset P_i* cup H, and w negative parent of i
forces S(w)\P_i* = H (proper subset would give a forbidden addition
strictly inside minimal H), but w precedes t topologically,
contradicting earliest choice. Walk arcs themselves as requirement
sources are covered by the same case split (target transition's
envelope bounds S(w)). Repeated vertices: requirements union; only
pos/neg clash matters, excluded above. Negative closed walk contains
negative simple cycle. QED modulo standard core/auxiliary
decomposition. This supersedes the SOL5_FABLE4_REVIEW caveat that
definitions were unavailable: with full text, 4,248->2 is
proof-supported (enumeration itself not rerun; Fable UI route
independently collapses k=4 to Ruet, so convergence is strong).

## Repeated-auxiliary test (§10.2): PASS
verify2/sol6_attacks.py part1: random expansions with only 1-3
auxiliaries shared across all core rows (forced reuse/overlap),
reduced map computed from wiring, private hypercycle detected by
independent transition-cycle enumeration, local negative cycle checked
by brute force over all states. Result: tested=4601 valid maps,
obstructed=991, violations=0 [calc: sol6_attacks.py part1, seed
20261215]. Note: first run reported mass "violations" — bug in my
harness (brute-force checker returns state 0, falsy), not in Sol's
theorem; fixed and rerun. This does not literally construct Sol's
lifted walk, but tests the theorem implication in the repeated-aux
regime he flagged.

## Singleton-group factorization (§9): equivalence SOUND, tested
Proof check: in a singleton-support expansion with no self-dependence
(no arcs into core i from V_i — implied by P_i*, H_i excluding i),
every simple original cycle alternates core vertices and within-group
positive segments; segment for transition j->i lies in V_j (positive
arcs into aux stay in group; final arc into core i from V_j). Each
group supplies at most one segment (its core vertex appears once).
Path choices per group independent. Hence: all lifts of a negative
core cycle delocalized iff some group guarantees a triple for every
path choice — if no group guarantees, choose per group a path with
no triple sourced in that group; concatenation is a lift whose triple
source would have to lie in some group, contradiction. External
groups (core outside cycle) included correctly: their positive arc
must land on a cycle core vertex or same-group aux on a segment;
guarantee quantification over segment choices handles both.
Caveats: (i) equivalence is about delocalization of lifts of core
cycles with a FIXED sign/term choice per transition — solver must
enumerate sign choices where a group offers both signs into a core
row (text does not state this; presumably handled); (ii) core cycles
of length 2 and transitions where segment is just core j itself
(direct arc) must be included; (iii) group configuration enumeration
completeness (all acyclic positive wirings + outgoing selections) is
code, not in workspace — unverified.
Random test part2: 3,000 valid singleton expansions (k=3,4, group
sizes 1-3), brute LHS (every negative simple original cycle has
triple) vs RHS (every negative core cycle has guaranteed group):
equiv_fail=0, both_true=1992, both_false=1008 [calc: sol6_attacks.py
part2, two seeds]. An earlier unconstrained version failed exactly on
own-group arcs into core i (self-dependence), confirming that
hypothesis is load-bearing and must be explicit in the solver.

## Support-resource completeness (§8): NOT VERIFIED — gaps in text
The relaxation direction is right (necessary recipes, relaxed
coexistence), but completeness of the recipe enumeration cannot be
checked from the text alone. Specific points the code must handle,
none stated explicitly:
1. Core-vertex blocker sources: triple source u may be a core vertex
   (support {u}, no auxiliary resource). If recipes only count
   auxiliary supports, constraints could over-exclude. Similarly
   path predecessor / blocker positive arc source may be core.
2. h = i case: triple targets a,b distinct cycle vertices; positive
   arc into segment entering i, negative arc into h != i is forced
   only if positive target is on segment i... if positive arc lands
   on segment entering i' != i, negative target can be i. Recipe
   generation must quantify over which segment receives the positive
   arc, not fix it to the transition under consideration.
3. Distinctness/multiplicity: blocker source distinct from path
   predecessor and from segment vertex v; if the same auxiliary
   could serve two recipe roles, multiset [{j},{j}] overcounts;
   conversely one vertex with two arcs is one resource. Text
   mentions distinctness for location B but not the accounting.
4. Term choice quantification: constraint per (cycle, term choice)
   is valid only if actual expansion realizes SOME choice and
   blocker recipe exists for that choice; requiring recipes for ALL
   choices is stronger — sound only if every choice is realizable
   simultaneously as a lift (earliest-parent choice per transition
   gives one specific lift; other term choices may have no lift in
   the actual net, so demanding their blockers could over-exclude).
   This is the sharpest soundness question in §8.
5. Envelope U_i for mixed transitions and common-descendant
   exclusion boundary (h ancestor of receiver, receiver = source
   cases) — §2 theorem now proved (activity argument, see
   CANDIDATE_VERIFY2.md), but recipe-level application unverified.
Verdict: §8's 39->4 is plausible and convergent with Fable's UI route
(k=5 closed independently), but as a standalone exclusion it remains
conditional on code not in workspace. Request bundle if this chain
ever becomes load-bearing. §9's 4->0 inherits §8's conditionality
plus its own enumeration completeness.

## Bottom line
Hypercycle theorem: proved on inspection + 991/991 obstructed random
shared-aux expansions have local negative cycles. Singleton
factorization: equivalence proved + 3,000/3,000 random equivalence.
Support-resource: unverified, four named soundness questions above.
Conditional n<=11 => k>=6 now has two independent routes (Fable UI,
checked; Sol chain, partially checked) plus MoistGavin [12,12] above
both.
