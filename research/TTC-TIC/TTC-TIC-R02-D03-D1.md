# TTC-TIC-R02.D.03 — D1 floor and anchor pilot
Date 2026-12-06. D1=E_D0+c*epsilon sum_edges(1-cos(theta_i-theta_j))+kappa/2 sum_i(g_i-1)^2. epsilon=.5,kappa=4. Floor-only omits anchor. Local run seed 20261209. n=4,8,16; path/cycle/complete; 3 initializations per n/topology, c=.5,2 shared; 54 paired scenarios (27 independent initial draws), 200 Armijo iterations each. Six modes, 324 trajectories, 64800 iterations in final run (earlier five-mode run superseded). All edges get floor, not a validated KCC edge classification.
Common synthetic endpoint: R>=.99 and amplitude RMSE<=.1. Collapse indicator: at least one final abs(g)<.1. No energy increase >1e-12 in any mode. Evaluation counts include line search, not equal FLOPs.
|mode|sync/54|joint/54|collapse/54|calls|median R|median RMSE|
|---|---|---|---|---|---|---|
|D0|28|13|23|29691|.9991735358562666|1.0441705412122413|
|D1-floor|49|18|2|33018|.9999999999999999|.9890504720127963|
|D1-anchor|48|48|0|37111|1|4.4658075826523235e-9|
|fixed initial weighted|46|0|0|33329|.9999999999999997|.28623611914151137|
|fixed initial uniform|48|0|0|24952|.9993475188221475|.28623611914151137|
|direct target uniform|48|48|0|24952|.9993475188221475|0|
Direct-target sets g=1,t=0 before phase optimization; identical phases, deliberately different amplitude initialization to exploit known target. Added after initial pilot; exploratory. Equal success with fewer calls than D1-anchor; no demonstrated superiority. Fixed initial baselines structurally unable to repair amplitude. Endpoint RMSE is versus signed g=1, not abs(g). Collapse endpoint only, no claim about trajectory mechanism. Floor gives positive phase weights, not guarantee of global phase consensus. Anchor is soft, not hard permissions. D1 gradient adds c*epsilon sum sin(theta_i-theta_j) to phase and kappa*(g_i-1) to amplitude. Coercivity preserved by nonnegative additions under D0 assumptions.
Full code/results reported generated locally d1_pilot.py and d1-results.json in previous operation; this report archives summary, not raw files. No new CI run. No extension of 27 unfinished old cases, no diffusion benchmark. R02.D remains open. Next: heterogeneous conflicting/partial anchors and explicit constraints, compare direct projection, convex optimization, diffusion and phase ablation with equal budgets; investigate six unsuccessful D1 cases. R01 and R06 reserves maintained; no physical run or KONTeX modifications.
