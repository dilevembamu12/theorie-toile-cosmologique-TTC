# R02.D — Pilot robustness, 2026-12-06
R02.C remote run 47682815439 success; numerical equality not separately audited.
Local pilot executed: 48 cases, 4800 steps, 0 energy increases >1e-12, 21/48 residual <1e-6. Larger initial sweep timed out; reduced to n=4,8; path, cycle, complete; c=0,.1,.5,2; 2 replicates; 100 steps; seed 20261207 (label not execution date).
c=0: 12/12, median phase order .3617665786136564, max residual 1.9612009284604764e-8.
c=.1: 3/12, order .9969337551771771, max residual .08507274177325794.
c=.5: 4/12, order .9999899744733398, max residual .029583764427873534.
c=2: 2/12, order .6596239431388995, max residual .8826419014116921.
Unpaired initial states: no causal comparison. c=0 stationarity does not imply phase agreement. 27 unfinished at threshold, not evidence of divergence.
Hessian finite differences eps=1e-5 on 4-node cycle. Aligned equilibrium residual 0, spectrum zero global phase, smallest positive ~1, max 5.531370850074202. Zero amplitude equilibrium residual 0, four negative eigenvalues -1.84,-1.24,-1.24,-.64, four zeros, four positive. Perturbation .01 normal: aligned final residual 8.51767691043241e-10, distance .003461655752329837; zero final residual 3.331933669438553e-9, distance 2.0396092092615015. Two additional trajectories 100 steps each. No certified spectral enclosure. No benchmark against fixed-amplitude Kuramoto yet. Next paired initial conditions, larger graphs, longer iterations, compare cost and synchronization against fixed amplitudes and classical diffusion; verify numerical Hessian analytically. R02.D partial. R01 reserves, R06 full canonical source unresolved. No TTC-R or KONTeX changes.
