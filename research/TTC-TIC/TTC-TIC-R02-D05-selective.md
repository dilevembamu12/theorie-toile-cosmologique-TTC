# R02.D.05 — Selective activation pilot
Executed locally on 2026-12-06; RNG seed 20261211 is a label. 36 independent initial draws, 72 task instances, 288 policy evaluations. Cycle graphs n=8,16,32, 12 repeats. Shared quadratic reconstruction solved once per initial draw. Phase weights .5+g_i²g_j² fixed after reconstruction; no amplitude feedback. Target phase offsets known to all policies, first node locked to zero. Task labels supplied, not inferred. Phase gradient 200 steps at .15/max(1,max weight). Criteria RMSE<=.2 and, for cyclic tasks, wrapped angular RMSE<=.2 rad. Thresholds chosen for exploratory pilot, not independent confirmation.
|policy|success/72|reconstruction/36|cyclic/36|phase iterations|median cyclic angular RMSE|
|---|---|---|---|---|---|
|always off|36|36|0|0|1.718594875650037|
|always on|47|36|11|14400|.9023634503284313|
|selective|47|36|11|7200|.9023634503284313|
|classical router|72|36|36|0|0|
All lock errors zero at endpoint. Selective saves 50% phase steps vs always on by construction; not measured wall time or total computational cost. Classical direct assignment legitimately exploits known global offsets; no superiority of TTC-TIC. No automatic detection of task types, no genuine dynamic coordination or changing graph, no full D1 coupling, no KCC engine tested. Selection is a conventional rule, not novel. R02.D.05 pilot treated, R02.D remains open. Next D.06: partially observed pairwise offsets, noisy/conflicting measurements, time-varying topology and anchors; compare angular synchronization (spectral/least squares), fixed-weight and adaptive-weight methods, held-out seeds and common evaluation budget. Carry all previous reserves; no TTC-R restart or KONTeX changes.
