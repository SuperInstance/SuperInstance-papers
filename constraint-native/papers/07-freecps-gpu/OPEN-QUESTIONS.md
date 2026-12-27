# Open questions — paper 07 (updated each iteration; Casey 2026-12-27)

Ranked by (value × settlability). Each: falsifiable form, why, smallest
settling test sized for a minimal agent, touches, status.

1. **Does I4′ hold in the Rust `simulate` path, not just the Python harness?**
   Falsifiable: freecps-cli/core E10 at a=w=1, N=16, T≥20k gives mean m₆
   within 3 SE of 30+25/256. Why: every number here is from the Thor Python
   harness; the shipped crate is unmeasured. Smallest test: run the crate's
   simulate/check entry (or a 30-line Rust bin against freecps-core) at
   N=16, compare to exact_wick output. Touches: freecps-core/cli, paper 01
   (checker honesty). Status: OPEN — first thing a minimal agent should do.
2. **Odd N: does a 1/N bias term return?** With signs unbalanced by one,
   Σdᵢ=±a, components with odd t no longer vanish. Falsifiable: exact
   enumeration with weighted component sums predicts c₁/N coefficient;
   MC at N=15/17, a=w=1 confirms sign/magnitude. Why: I4-as-stated may be
   *accidentally right* for odd N — the invariant's domain was never stated.
   Smallest test: extend exact_wick.py component weight (10 lines), assert
   against MC N=15 T=60k. Touches: I4′ statement, freecps checker domain.
   Status: OPEN.
3. **Cross-topic (negative space): which other programme invariants have the
   wrong symmetry class / exponent?** I4 imported GOE's 1/N into a unitary
   ensemble. Falsifiable: audit named invariants in papers 01–06 for
   exponent claims without derivation; each either gets an exact-enumeration
   or genus argument or is downgraded to "unmeasured". Why: one wrong
   exponent burned weeks of GPU queue; the pattern may repeat. Smallest
   test: grep programme docs for scaling claims, table them with derivation
   status (1 hour, no GPU). Touches: papers 01–06, synergy standards.
   Status: OPEN.
4. **Cross-topic (negative space): where else is a Haar/random rotation paid
   for but distributionally free?** Operator-valued-free and
   finite-free-convolution work both conjugate by Haar unitaries; for
   spectral observables with an invariant summand the rotation is removable,
   for eigenvector/probe observables it is the physics. Falsifiable: for
   each such pipeline, state the observable class; spectral ones get a
   reduced form with ≥1.5× measured speedup or a written reason not.
   Smallest test: one pipeline, N=256, full-vs-reduced timing like
   gpu_bench.py. Touches: operator-valued-free, finite-free-convolution,
   paper 04. Status: OPEN.
5. **complex64 reduced pipeline: where does precision actually bite?**
   Falsifiable: fp32/complex64 moments at N=512, T=512 match complex128
   means within MC SE and run ≥1.8× faster on 4050. Why: if true, E10-class
   work halves again; bias (1e-5) vs fp32 roundoff on traces is the risk.
   Smallest test: dtype flag in gpu_bench.py, one run. Touches: Thor/4050
   throughput claims. Status: OPEN.
6. **Variance-reduced bias estimator (control variates / Rao–Blackwell):**
   can bias at N=128 be measured in <1 GPU-hour? Falsifiable: an estimator
   using exact conditional expectations (e.g. given G's diagonal, or
   antithetic D-sign pairing) cuts Var(m₆) ≥100× at w=0.2. Why: turns I4′
   from exact-only into a measurable at production N. Smallest test:
   prototype antithetic pairing at N=32, report variance ratio. Touches:
   I3 test design, paper 05 (anytime-valid monitoring of the same streams).
   Status: OPEN.
7. **I3 decisive test:** pooled-σ prediction vs slope-band. Falsifiable:
   σ from one T=4096 arm predicts SE(T) for T∈{16..1024} within pooled
   intervals at N=256/512. Smallest test: reanalyse recorded I3 cells +
   one fresh arm. Touches: freecps checker. Status: OPEN (analysis only).
8. **Eigenvector observables:** what is the cheapest correct pipeline when
   the rotation *is* needed (Theorem-B/control channels)? Falsifiable:
   one-Haar (not two) suffices when only relative orientation matters —
   H = D + V GUE V* vs full two-Haar: joint probe statistics agree, ~1.5×
   faster. Smallest test: equivalence z-test on a probe observable at
   N=64. Touches: freecps control module, paper 04. Status: OPEN.
9. **Registry truth:** freecps-core/cli 1.0.4 vs 1.0.5 — which is live?
   Smallest test: crates.io API/docs.rs check, update README. Status: OPEN
   (snapshot conflict recorded in PAPER §5).
10. **Frontier-model review round + full-paper packet.** Iteration-1 reviewers
    were small/local models given a claims summary, not PAPER.md; claude hit
    its weekly limit (resets Jan 1), zcode balance exhausted, thor-ask timed
    out. Falsifiable: a frontier reviewer given full text finds no fatal
    error beyond those already answered. Smallest test: one claude -p run
    post-reset with PAPER.md attached. Status: OPEN, owed.
11. **GPU timing repetitions:** single run per cell; repeat gpu_bench 5× on
    idle 4050, report median/IQR speedup. Status: OPEN.
