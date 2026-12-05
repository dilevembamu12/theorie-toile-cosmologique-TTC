# R23.A07.E — Independent temporal validation protocol (proposed)

Scope: periodic dimensionless R22 GPP only, not full canonical TTC or isolated-space stability.
Sources: bdg-benchmark-complete.json (run 47556165274), bdg-precision-partial.json (run 47557308861).
Do not modify the existing spectral benchmark or acceptance thresholds.

## E.01 — Direct tangent integration without generalized eigensolver
Use the original unprojected generator G(a,b)=(Lminus b,-Lplus a).
Integrate real vectors with scipy solve_ivp (DOP853), report solver status,
function evaluations, actual time grid and relative errors. No mass/translation
projection during integration. Record phase and translation overlap at output.
Initial probes: normalized spectral derivative of phi (each axis), phase,
and a seeded independent mass-tangent perturbation. Never claim a generic
probe is a pure eigenvector. For comparisons of individual modes, save the
actual reconstructed normalized real/complex eigenvectors from a separate
spectral run with commit and grid metadata. For a real growth eigenvalue use
the real vector. For oscillation use real and imaginary components as a pair.

## E.02 — Reference tests
Uniform analytic Fourier modes with gravity disabled (oscillatory) and enabled
(Jeans instability); compare exact 2x2 matrix exponential to time integration.
Check neutral phase mode and finite difference of nonlinear flow.
Require relative trajectory error <=1e-6 on these references; report convergence
under tighter tolerances (rtol 1e-8 then 1e-10, atol scaled by initial norm/grid).

## E.03 — Localized discriminating cases
First prioritize eta=1,n=8,L=20, where s=0.050200323621 and dense reference
corroborates the negative squared frequency. Integrate over t=0..60; expected
amplification exp(s*t), fit log amplitude only for a verified growing
eigenvector or after dominance is established. Compare signed projection
and orthogonal leakage, not just norm. Require relative slope error <=1%
and report fit window sensitivity. Use eta=-0.2,n=32 for oscillatory mode
4, compare phase and frequency over >=5 periods; require relative frequency
error <=1%. Do not assume identity of modes by index across grids.

## E.04 — Nonlinear cross-check
Use Box.step Strang splitting in the inertial frame, then rotate by exp(i*mu*t).
Evolve phi+eps*z and phi-eps*z with identical steps, form centered difference
to cancel common background drift to leading order. Compare with tangent
trajectory. Use eps=1e-4,1e-5,1e-6 relative to background L2 norm and at least
three time steps dt,dt/2,dt/4 (start dt=0.02 on n8). Record mass, energy,
background drift, phase alignment convention and difference convergence.
Do not renormalize during evolution. Reject nonlinear interpretation when
eps*amplification is not small or drift dominates. Reference tests precede
localized tests.

## E.05 — Near-zero modes
For s~1e-6 the nominal growth time is enormous; short integration cannot
establish sign. Do not extrapolate short-time slopes into a stability claim.
Use direct translation and phase residuals, short-time drift and tighter
stationary/spectral error bounds; report inconclusive when separation fails.
A Jordan chain may yield secular growth even at zero eigenvalue.
The heuristic sign_resolved flag is not a certified enclosure.
At fixed periodic L, continuous translation symmetry holds in the continuum;
finite L alone does not break it, while grid aliasing and imperfect stationarity
can. No projection may silently remove unstable modes.

## Evidence and gates
Archive JSON with source commit, dependency versions, grid, eta, mass, mu,
stationarity, initial vector provenance, integrator tolerances, steps, time
samples, residuals, fit errors and limitations. No global stability certificate.
Status: protocol only; implementation and independent integration pending.
