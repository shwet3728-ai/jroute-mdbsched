# Step 1 Report - Mathematical Check and PnC Value Simulation (Laptop)

Date: 2026-12-06  
Location (Device A): `/Users/shwet/Device-A/research/energy-efficient-ai/`  
Status: **Done (math/proxy simulation). Not hardware-validated.**

## 1. Goal

Check the proposed formulas mathematically (feasibility/constraint behavior) before real experiments. Because this laptop cannot run full NVIDIA GPU energy-counter validation (no CUDA/NVML) and Step 2 task/trace is not selected yet, we used a **laptop-friendly mathematical/proxy simulation** and changed parameter values in all planned combinations (Cartesian product / PnC where order matters).

## 2. Laptop capability (why simulation first)

- MacBook Air, Apple M3, 8-core CPU, 10-core GPU, 8 GB unified memory, macOS arm64.
- No NVIDIA GPU / CUDA / NVML / DCGM / HBM byte counters.
- Therefore: can do formula checks, simulations, small prototypes, logs. Cannot do final physical bytes-vs-joules proof.

## 3. What was checked

### 3.1 J-ROUTE math (Gap 1)

Formulas checked (structure/constraints):

- `a*(x) = argmin_{a in A(x)} E[J_total(x,a)|x]  s.t.  P(C(x,a)=1|x) >= tau`
- Practical: `a_hat(x)=argmin J_hat(x,a) s.t. p_cal(C=1|x,a) >= t_tau`
- Cascade expected energy: `E[J_total] = sum_i P(reach i|x,a) * E[J_i(x)|x]`
- Cascade success: modeled with explicit accept/escalation semantics (see assumptions)
- End-to-end components: `J_total = J_router + J_prefill + J_decode + J_verify + J_tools + J_retry_or_escalation + J_host_overhead` (represented as proxy totals in simulation)

**Parameter sets (PnC / cartesian product):**

| Parameter | Values tested |
|---|---|
| small `p_correct` | 0.40, 0.60, 0.80 (v1) / 0.50, 0.70, 0.85, 0.95 (v2) |
| small `E_j` | 1.0, 2.0 (v1) / 0.5, 1.0, 2.0 (v2) |
| small latency | 0.5, 1.0 s (v1) |
| medium `p_correct` | 0.60, 0.80, 0.90 (v1) / 0.70, 0.85, 0.95 (v2) |
| medium `E_j` | 3.0, 5.0 (v1) / 2.0, 4.0 (v2) |
| large `p_correct` | 0.85, 0.95, 0.99 (v1) / 0.90, 0.97, 0.99 (v2) |
| large `E_j` | 8.0, 12.0 (v1) / 6.0, 10.0, 16.0 (v2) |
| `tau` | 0.70, 0.80, 0.90 (v1) / +0.95 (v2) |
| `t_tau` margin | +0.00, +0.05 (cap at 1.0) |
| verify overhead `J_verify` | 0.05, 0.20 (v1) / 0.0, 0.1, 0.5 (v2) |
| accept threshold | 0.50, 0.70 (v1) / 0.5, 0.8, 0.95 (v2) |
| router overhead | 0.01, 0.05 (v1) / 0.01, 0.1 (v2) |
| cascade orders | all permutations of 2 and 3 models from [small,medium,large] (PnC) |

**J-ROUTE v1 result (82,944 combinations):**
- feasible decisions: 67,584
- fallback (no feasible action under `t_tau`): 15,360
- math/constraint violations: **0**
- feasible cases with energy saved vs always-large: 41,472
- feasible cases with quality >= large: 32,256
- chosen action types: single = 82,944 (no cascade selected by this simplified rule)

**J-ROUTE v2 result (93,312 combinations, clearer cascade semantics):**
- feasible: 77,760; fallback: 15,552
- math/constraint violations: **0**
- feasible with energy saved vs always-large: 58,320
- feasible with quality >= large: 31,698
- chosen action types: single = 93,312

**Interpretation (honest):**
- The optimization/constraint math is consistent (no negative energy, no probability out of range, no feasible-constraint violation).
- In this simplified cascade model, single-model choices dominated. That does **not** prove cascades are useless; it means cascade benefit depends on real acceptance/calibration behavior, verification cost, and workload distribution. This is a limitation to test in Step 3 with real measured `J_i` and calibrated `p_cal`.

### 3.2 MDB-Sched math (Gap 2)

Formulas checked (structure/constraints/proxy behavior):

- `min_{pi} E[BytesMoved_hi_cost(pi)]` s.t. TTFT/TBT/fairness
- `E ~= sum_l N_bytes_l * e_l + E_compute + P_static * T`
- `BytesMoved = B_weights_load + B_KV_read + B_KV_write + B_KV_swap_or_spill + B_activation_spill` (proxy decomposition)
- `deltaB(r,g)=I[cold_model(g)]*W_m + KV_miss(r,g) + Spill(r,g) - PrefixReuse(r,g)`
- `g*(r)=argmin_{g in Feasible(r)} deltaB(r,g)`

**Parameter sets (PnC / cartesian product):**

| Parameter | Values tested |
|---|---|
| model | M1 (2 GB), M2 (7 GB) |
| prefix tokens | 0, 256, 1024 |
| KV needed tokens | 256, 1024 |
| output tokens | 64, 256 (grid) / 64,256,1024 (sensitivity) |
| SLO tightness | tight/loose (TTFT/TBT limits) |
| placement states | hot+prefix, hot+no prefix, warm other model+prefix, cold+no prefix, hot+memory pressure (+ slow low-bytes cases in sensitivity) |
| `b_per_kv_token` | 128, 256 bytes/token |
| `e_hbm_j_per_byte` | 1e-11, 5e-11 (grid) / 1e-12..1e-10 (sensitivity) |
| `P_static` | 50, 150 W (grid) / 20,100,300 W (sensitivity) |
| spill penalty bytes | 0, 50,000,000 |

**MDB-Sched v1 result (768 cases):**
- feasible: 768, fallback: 0, violations: **0**
- bytes saved vs cold baseline: 768/768
- proxy energy saved vs cold baseline: 768/768
- min-bytes == min-energy (proxy): 768/768
- chosen placement: `gpu_hot_same_model_prefix` in all tested grid cases

**MDB-Sched sensitivity v2 (27 cases, includes slow low-bytes candidate):**
- min-bytes == min-energy: 27/27 in this tested set
- no violations
- note: a divergence case is theoretically possible when bytes term is tiny and runtime/static power dominates; we did not observe it in this small constructed set, so this remains an assumption to validate with real measurements.

**Interpretation (honest):**
- The byte-accounting and SLO-feasibility math is consistent in tested ranges.
- `deltaB` works as a proxy decision score. But it must not be claimed as exact physical energy minimum without runtime/static-power term validation (`P_static*T`) and real counters.

## 4. Mathematical validity conclusion (Step 1)

| Check | Result | Notes |
|---|---|---|
| Dimensional consistency | Pass | J, W*s, bytes*J/byte, etc. consistent (see definitions doc). |
| J-ROUTE constraint logic | Pass | No constraint violations in 176,256 simulated combinations total (v1+v2). |
| J-ROUTE fallback behavior | Pass | When no action meets `t_tau`, fallback selects highest `p_correct` then lower energy (documented). |
| MDB-Sched bytes/SLO logic | Pass | No negative-byte or SLO-feasibility violations in tested cases. |
| Cascade usefulness | Not proven by this proxy | Needs real calibration + measured step energies. |
| Bytes => Joules causality | Not proven | Proxy supports plausibility; real hardware counters required. |

## 5. What must be tightened before real implementation (from math check)

1. Define acceptance rule for `C(x,a)=1` per task (exact match/F1/tests/pass@1).
2. Use calibrated `p_cal` (not raw confidence) and log violation rate.
3. Define `J_total` measurement boundary (router+prefill+decode+verify+tools+retry+host overhead).
4. Define bytes scope (`N_bytes_l` levels counted) and avoid logical/physical byte mixing.
5. Keep `P_static * T` term in energy attribution; do not claim bytes-only == joules.
6. Report missing counters as “not measured” (especially on this M3 laptop).

## 6. Files generated (Step 1)

- `implementation/step1_math_simulation/run_math_simulation.py` (v1)
- `implementation/step1_math_simulation/run_math_simulation_v2.py` (J-ROUTE v2)
- `implementation/step1_math_simulation/run_mdbsched_sensitivity.py` (sensitivity v1)
- `implementation/step1_math_simulation/run_mdbsched_sensitivity_v2.py` (sensitivity v2)
- `experiments/simulation/results/jroute_math_simulation.csv`
- `experiments/simulation/results/jroute_math_simulation_summary.json`
- `experiments/simulation/results/jroute_math_simulation_v2.csv`
- `experiments/simulation/results/jroute_math_simulation_v2_summary.json`
- `experiments/simulation/results/mdbsched_math_simulation.csv`
- `experiments/simulation/results/mdbsched_math_simulation_summary.json`
- `experiments/simulation/results/mdbsched_sensitivity.csv`
- `experiments/simulation/results/mdbsched_sensitivity_summary.json`
- `experiments/simulation/results/mdbsched_sensitivity_v2.csv`
- `experiments/simulation/results/mdbsched_sensitivity_v2_summary.json`
- `experiments/simulation/results/step1_summary.json`

## 7. Next step

Proceed to **Step 2**: select one coding/QA task and one prefix-sharing trace that is realistic for M3 8GB, and document the selection form.
