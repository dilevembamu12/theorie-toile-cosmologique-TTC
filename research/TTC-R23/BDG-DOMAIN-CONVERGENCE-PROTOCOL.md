# R23.A07.F — Dynamic finite-domain convergence

Scope: periodic mean-subtracted GPP of R22; not isolated-space or canonical TTC stability.
Reference: bdg-precision-complete.json, run 47557308861. Curvature extrapolations are not frequency extrapolations.

Stage F01: fixed dx=0.625 (L20,n32 reference; L30,n48; L40,n64).
Use all three CASES unchanged, stationary tolerance 1e-11, spectral tolerance 1e-8,
six modes, maxiter 400. Report stationarity, mass error, B positivity screen,
all generalized/full residuals, translation overlaps and sign diagnostics.
Retain negative and unresolved modes. Compare lowest accepted positive
nontranslation frequency (translation overlap <0.001, resolved sign) across
domains, not blindly the fourth index. Label comparison as ordered spectral
statistic, not proof of tracking the same eigenbranch. Inspect multiplicities.
Target adjacent relative variation <=1%; this is a numerical diagnostic only.
Compare profile rms radius and peak density. No certification from partial spectrum.

Stage F02: extend to L50,n80 and L60,n96 only after resource and convergence
audit of F01; n96 has 884736 spatial points. Do not silently substitute coarser
grids. If compute budget is inadequate, report a separate fixed dx=5/6 study
with matching L20,n24 strict stationary reference. Keep these series distinct.

Stage F03: compare descriptive fits in 1/L, 1/L^2, 1/L^3 after sufficient data.
Do not transfer fitted coefficients of Lplus curvature to BdG frequencies.
Check spatial refinement at selected large domains before claiming continuum
convergence. Track actual eigenvectors or invariant subspaces across grids
if mode identity is required.

Status: F01 configured, F02/F03 pending. No global stability claim.
