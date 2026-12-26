# QVIT protocol

[Back to QVIT-H9](README.md)

This is a condensed English rendering of the working protocol. The original, in Russian, is [`protocol.original.ru.md`](protocol.original.ru.md) and is kept unchanged. The protocol was fixed before the first computation, and every change was appended as a dated amendment before the computation it governs. Amendment numbering follows the original. Times and protocol checksums are in [`provenance.md`](provenance.md). File names refer to the working folder; files not published here are described in [`history/`](history/).

## 1. Goal

Build a stand-alone quantum-inspired optimizer that outperforms NO-QPSO (variant V4 of the first case) and IPOP-CMA-ES. IPOP-CMA-ES serves only as an external reference and is not used inside the algorithm. If the goal is not reached, the failure is recorded and analysed.

## 2. Construction (`qcore.py`)

**State.** A Gaussian wave packet, |ψ|² = N(μ, Σ).

**Generation.** One Trotter step of imaginary-time evolution under H = −κ∇ᵀM∇ + f(x), projected onto Gaussian states.

1. **Potential step.** The operator e<sup>−Δτ f</sup> acts on the amplitude, so the sample is reweighted by w<sub>i</sub> ∝ e<sup>−2Δτ f<sub>i</sub></sup>. Δτ is chosen so that the effective sample size is 0.3λ (adaptive imaginary-time step). The weights are invariant to shifts and scaling of *f*.
2. **McLachlan projection**, a natural-gradient step: μ ← Σ w<sub>i</sub> x<sub>i</sub>; Σ ← (1 − c)Σ + c Σ w<sub>i</sub>(x<sub>i</sub> − μ<sub>old</sub>)(x<sub>i</sub> − μ<sub>old</sub>)ᵀ with c = 2N<sub>eff</sub>/((d + 2)² + N<sub>eff</sub>). The convex combination keeps Σ positive definite.
3. **Kinetic step**, exact for a Gaussian: Σ ← Σ + κΔτ·M, with γ = κΔτ = c/4 (κ follows the spread of *f*, so it vanishes as the packet converges). Mass-tensor variants: **K0** no kinetic term; **KI** isotropic mass M = (tr Σ/d)·I; **KS** mass from the packet's geometry, M = Σ.

**Restarts** are a classical engineering mechanism, as in IPOP, and are not called quantum: new packet with μ ~ U[−4, 4]<sup>d</sup>, Σ = 4I, λ = 4 + ⌊3 ln d⌋ doubled at each restart; stop when the largest width < 2·10⁻¹¹, the condition number of Σ > 10¹⁴, the spread of best values over 10 + ⌈30d/λ⌉ generations < 10⁻¹², or no improvement for 100 + 100·d<sup>1.5</sup>/λ generations.

**Excitations (stage 2 only).** Mechanism Q1 from the preceding study: a mixed state of δ-wells; basis chosen by the thermal density matrix of a two-level system (β = 2 ln 9, Γ calibrated to [0.1, 0.9]); 20% of the budget; base point is the best point of the run; widths and orbitals taken from Σ.

**Structural check, before the protocol** (`test_qcore.py`): on a quadratic with d = 6 and condition number 10⁴, without restarts, K0 and KS learn the shape A⁻¹ (slopes −1.01 and −1.00) and converge; KI loses the shape (slope −0.21) and diverges. Forecast: KI fails stage 1.

## 3. Stage 1 — core without excitations

f1, f2, f5–f14 (the 12 functions where IPOP-CMA-ES reaches 100% in both dimensions); d = 5 and 20; instances 6–10; budget 10⁴·d; 51 targets. Configurations K0, KI, KS; references IPOP-CMA-ES and NO-QPSO; 600 runs. A core passes if its mean is not below IPOP − 2 points in both dimensions. A passing kinetic variant is preferred, then K0; if none passes, stop.

## 4. Stage 2 — full test (only after stage 1)

The selected core with and without excitations; 24 functions, d = 5 and 20, instances 6–10. Criteria for the full algorithm: mean at d = 20 at least IPOP + 2 points; at d = 5 above IPOP; each of the five BBOB groups in each dimension not below IPOP − 2 points; above NO-QPSO in both dimensions. Statistics are reported but are not criteria. Stop after stage 2; confirmation on new instances only after discussion.

## 5. Storage

SQLite through `complexitylab.runner` (atomic writes, resumable); a snapshot after each block; progress log in `STATUS.md`.

## Amendments

**1 — Round B: corrected c, BIPOP restarts, early-stopping filters.** c capped at 0.9 (for λ ≥ (d + 2)²/0.3 it exceeded 1; error found in review). BIPOP restarts (Hansen 2009); excitations unchanged; no kinetic term. Goal refined by the team: at minimum parity with IPOP-CMA-ES in quantum terms; superiority noted if reached. Parity: mean and every group not below IPOP − 2 points. Superiority: ≥ +2 at d = 20, > 0 at d = 5, every group ≥ −2. Stages with early stop on instances 6–10: d = 5 all functions; d = 20 group 4; d = 20 the rest.

**2 — Manual track: damped Heller packet.** The conjugate momentum of the width matrix (Heller's chirp, including the breathing mode) accumulates the whitened logarithmic increment of the K0 projection, with critical damping g = min(1, 2√c) and carried momentum clipped to eigenvalues in [−0.5, 0.5]. The centre has no inertia (critically damped). IPOP restarts (BIPOP hurt in round B). The full algorithm adds Q1 excitations and an "energy-gap" stop. Filters on instances 6–10, stop at the first failure: F1 core speed on f1 and f10 (speed-up ≥ 2 at d = 20 and ≥ 1.5 at d = 5 to reach 10⁻⁸); F2 failure sites f15, f21, f23 at d = 5 (mean ≥ IPOP − 2); F3 parity at d = 5; F4 group 4 at d = 20; F5 remaining functions at d = 20.

**3 — Manual track v2: decoherence and collapse.** F2 failed on f23: packets did not shrink on a rugged function. Shape: Heller chirp, momentum carried only by its trace-free part. Scale: the phase momentum p of the centre accumulates whitened centre steps; coherence κ = ‖p‖²/d − 1 widens the packet when positive and collapses it when negative. Stated caveat: functionally this is the role of CSA in CMA-ES. Filters F1–F5 as before.

**4 — v2 without the energy-gap stop.** F2 failed for the full v2 (f23: 62% vs 86%): the energy-gap rule killed packets prematurely. Variant full3 removes it; F1 and F2 recomputed. Caveat: the design is being tuned on instances 6–10, so the final judgement belongs to new instances.

**5 — Larger instance sets for parity filters.** F2 for full3 formally failed on instances 6–10 (83.1 vs 90.1, because of f23). On fresh instances 11–30 for both algorithms, f23 was 84.6% vs 64.4% and f21 89.5% vs 87.9%: the outcome on f23 is nearly binary per instance and the five-instance gap was sampling noise. Parity filters are computed on larger sets: F3 on 11–30, F4 and F5 on 6–15. The report states F2 on 6–10 as failed.

**6 — Adaptive population of the excited channel.** F3 failed only on group 4 (f19: 30% vs 51%). About ×1.25 of the ×1.5 speed gap comes from the fixed 20% excitation share. A two-level thermal density matrix "packet / excitations" sets the share between 0.045 and 0.405 from each channel's improvement rate.

**7 — Median-stagnation restart.** F3 with Amendment 6 failed (group 4 −6.3); the adaptive share is worse and is withdrawn. On f19 a packet hovered for 1,000+ generations while tiny improvements reset the stagnation counter. Variant H7: full3 plus a classical median-stagnation rule (window 120 + ⌈30d/λ⌉ generation bests; stop if the median of the last 20% is not below that of the first 20%).

**8 — F4 for H7 run as a diagnostic.** F3 failed only on f19 (group 4 −4.2) while the mean at d = 5 was +5.4. F4 is run to find the next problem early; it does not change the pass/fail decision.

**9 — Ensemble-dependent decoherence (H9).** On f18 at d = 20, H7 packets with λ = 48–192 collapsed to width 2·10⁻¹¹ while 0.02–2.5 from the optimum; IPOP keeps width/distance near 3–4. The collapse rate was 2.4–3.8 times that of CSA, growing with λ. The scale step is divided by D = 1 + 2·max(0, √(N<sub>eff</sub>/d) − 1), a self-averaging of the coherence measurement in a large ensemble (functionally the CSA damping term). Filter G4: group 4 at d = 5 (11–30) and d = 20 (6–15) not below IPOP − 2.

**10 — Damping D + c<sub>p</sub> (H10).** G4 for H9 narrowly failed (−2.29 and −2.94). H10 adds the momentum memory rate to D, removing the last explicit difference from the CSA damping term.

**11 — H9 is the best variant.** G4 for H10 failed and was worse (−5.96 and −4.24); Amendment 10 is withdrawn. F3 and F5 for H9 are run as a diagnostic map.

**12 — Stage R: IPOP-CMA-ES rebuilt from quantum steps; hard cases first.** QVIT-R is a quantum layer with a known classical limit: CMA-ES (Hansen's 2016 tutorial, with active update) written as a damped Gaussian packet, without pycma. Diagnostic: share of IPOP restarts that return to an already visited basin at d = 20 — f21 30%, f22 38%, f24 0%. Filters with early stop: R1 hardest cases (f16, f18 at d = 20; f19, f23 at d = 5), mean ≥ IPOP − 2; R2 speed on f1, f8, f10, median evaluations to 10⁻⁸ ≤ 1.3 × IPOP; R3 parity on all functions.

**13 — Stage R passed; excitations first.** R1 74.2 vs 74.9; R2 0.99–1.14; R3 +0.88 and +0.87, all groups ≥ −2. Filter S1: QVIT-R plus Q1 excitations, superiority and parity criteria on the R3 sets.

**14 — Reconstruction accuracy: pycma 4.6 coefficients.** S1 failed (means +5.50 and +5.12, group 4 −2.08 and −4.00). On f16 at d = 20, QVIT-R packets stopped earlier than pycma at the same λ. Cause: tutorial coefficients differ from pycma defaults (step damping 1.40 vs 3.05 at λ = 48, d = 20; c<sub>σ</sub>; the 0.25 offset in c<sub>μ</sub>). Corrected to the pycma formulas; this is a correction of the reconstruction, not tuning.

**15 — Freeze and held-out test of QVIT-R.** Frozen: `qcore_r.py`, `qcore.py`, `run_blind.py`. QVIT-R + excitations vs IPOP-CMA-ES; 24 functions; d = 5 and 20; new instances 156–170; two seeds per instance for both algorithms (repository seed and seed + 1); 2,880 runs. Analysis rules fixed now: mean of two seeds per instance; per-instance differences; paired bootstrap over 15 instances, 10,000 resamples; noise floor IPOP seed 0 vs seed 1. Criteria: mean at d = 20 ≥ +2, at d = 5 > 0, every group ≥ −2. Intervals and noise floor are reported but are not criteria.

**16 — Freeze and held-out test of QVIT-H9 on a new block.** Frozen (SHA-256 in `FREEZE_H9.txt`): `qcore_h9.py`, `qcore_h2.py`, `qcore_h.py`, `qcore.py`, `run_blind9.py` (the manifest also records the reference module `qiopt/experiment.py` of the first case). Algorithm: imaginary-time packet with Boltzmann weights and McLachlan projection; Heller chirp; decoherence and collapse with ensemble damping; Q1 excitations (share 0.2); IPOP restarts with median stagnation. Design: H9 vs IPOP-CMA-ES; 24 functions; d = 5 and 20; instances 171–185, never used before; two seeds per instance for both; 2,880 runs. Analysis as in Amendment 15. Criteria: (a) point criteria as before; (b) a group shortfall is significant only if the upper end of its 95% interval is below zero. Both are reported. Speed cost from the same runs: median evaluations to 10⁻⁸ on f1, f10, f12 and mean AUC. Invariance: Boltzmann weights are invariant to shifts and positive scaling of *f*, not to non-linear monotone transformations.

**17 — Origin of the H9 gain on f21/f22 (exploratory, not confirmatory).** Purpose: attribution, not a new claim. Development instances 11–30, one seed, f21 and f22, d = 5 and 20. `qcore_abl.py` is a copy of H9 with switches; its baseline reproduces stored H9 runs bit for bit (checked on three problems). Variants change exactly one element: V1 positive log-rank weights instead of Boltzmann weights; V2 no Heller chirp (g = 1); V3 no median-stagnation rule; V4 no excitations. Plus IPOP-CMA-ES on the same instances. An element is said to carry the effect if switching it off removes at least half of the summed V0 − IPOP gap over the four cells. The heading of this amendment in the original carries a mistyped time; see [`provenance.md`](provenance.md).
