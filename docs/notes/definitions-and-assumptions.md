# Definitions and Assumptions (Tight)

Date: 2026-12-06  
Project: Energy-efficient LLM serving (Gap 1: J-ROUTE, Gap 2: MDB-Sched)  
Purpose: Remove ambiguity from formulas. Every term used in the design must have a clear meaning, unit, scope, and measurement method.

---

## 0. Global conventions (apply to all formulas)

### 0.1 Units
- Energy: Joule (J)
- Power: Watt (W) = J/s
- Time: second (s)
- Temperature: Kelvin (K)
- Data size: bytes (B); bits only when explicitly stated
- Frequency: Hz (1/s)

### 0.2 Symbols and operators
- `E[...]` = expected value (average) over randomness/workload uncertainty.
- `P(...)` = probability.
- `I[condition]` = indicator function (1 if condition is true, 0 if false).
- `argmin` = choose the option that gives minimum value.
- `~=` or `~` = approximation (not exact equality).
- `>=` = lower bound.

### 0.3 Scope rules (to avoid double counting)
- `E_compute`, `E_data_movement`, `E_memory`, `E_control`, `E_overhead` must be defined with non-overlapping accounting rules in an experiment.
- Default rule for this project:
  - `E_data_movement`: energy attributed to moving bytes across memory/interconnect levels (HBM/DRAM/PCIe/NVLink/CXL/on-chip transfers when measurable).
  - `E_memory`: memory-device internal energy not already counted as movement (e.g., refresh/activation where measurable). If not measurable separately, fold into `E_data_movement` and state this.
  - `E_compute`: arithmetic/logic execution energy (MACs, vector/tensor ops).
  - `E_control`: scheduling/routing/control-plane CPU/GPU overhead.
  - `E_overhead`: idle/static share, OS/runtime overhead, and uncategorized residuals.
- Every report must include an "accounting note" stating which categories were merged.

### 0.4 Measurement boundary
- **Request-level (Gap 1):** from request arrival (or routing start) to final accepted answer.
- **Token-level (Gap 2):** per generated token during decode, or per request with token-normalized metrics.
- **System boundary:** specify whether measurement is GPU-only, host+GPU, or facility-level (with PUE).

### 0.5 "Correct/acceptable answer"
- `C(x,a)=1` only when task-specific acceptance criteria are met.
- Examples (must be chosen per task before experiments):
  - coding: tests pass
  - QA: exact match/F1 >= threshold
  - classification: label correct
- The acceptance rule must be fixed before A/B testing.

---

## 1. Physics / background formulas

### 1.1 Landauer limit
**Formula**
`E_min >= k_B * T * ln(2)`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `E_min` | Minimum energy dissipated as heat for irreversible erasure of 1 bit | J/bit | Lower bound, not typical device energy |
| `k_B` | Boltzmann constant | J/K | 1.380649e-23 J/K |
| `T` | Absolute temperature of environment/system | K | Use actual temperature; 300 K is a reference |
| `ln(2)` | Natural logarithm of 2 | dimensionless | From 2 possible bit states |

**Purpose:** Sets a physics floor.  
**Why used:** To show the current AI energy problem is mostly engineering (far above floor), not violation of physics.  
**Not used for:** direct optimization target in LLM serving.

### 1.2 CMOS switching energy/power
**Formulas**
`E_switch ~ C * V^2`  
`P_dyn = alpha * C * V^2 * f`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `E_switch` | Dynamic energy per switching event/transition | J | Approximation |
| `C` | Effective switched capacitance | F | Device/circuit dependent |
| `V` | Supply voltage | V | |
| `P_dyn` | Dynamic switching power | W | Excludes leakage/static power |
| `alpha` | Activity factor (switching probability per cycle) | 0-1 (dimensionless) | Workload dependent |
| `f` | Clock/switching frequency | Hz | |

**Purpose:** Explains hardware-level energy scaling.  
**Limitation:** Real systems also include leakage/static power and non-ideal effects.

---

## 2. System accounting formulas

### 2.1 Task energy decomposition
**Formula**
`E_task = E_compute + E_data_movement + E_memory + E_control + E_overhead`

| Term | Definition | Unit | Default measurement method |
|---|---|---|---|
| `E_task` | Total energy for one defined task | J | Power integral over task window |
| `E_compute` | Energy for arithmetic/logic operations | J | Estimated from profiled op energy or attributed model |
| `E_data_movement` | Energy for moving bytes across memory/interconnect hierarchy | J | Counter-based estimate: sum(N_bytes_l * e_l) or attribution model |
| `E_memory` | Memory-device internal energy not counted in movement | J | If unavailable, merge into data movement and document |
| `E_control` | Routing/scheduling/control-plane energy | J | CPU/GPU power during control window |
| `E_overhead` | Remaining system overhead (idle share/runtime/OS) | J | Residual = E_task - known components (if using residual method) |

**Purpose:** Makes optimization targets explicit.  
**Rule:** Do not double-count bytes moved as both `E_data_movement` and `E_memory` unless explicitly split and justified.

### 2.2 Facility energy
**Formula**
`E_total_facility = PUE * E_IT`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `E_total_facility` | Total data-center energy (IT + cooling + power delivery losses) | J | Facility-level scope |
| `PUE` | Power Usage Effectiveness = total facility power / IT power | dimensionless | >= 1.0 |
| `E_IT` | IT equipment energy | J | Servers/network/storage |

**Purpose:** Converts device/server energy to facility-level energy when needed.

### 2.3 Power-to-energy measurement
**Formula**
`J = integral P(t) dt ~= sum_s P_s * delta_t`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `J` | Measured energy | J | Over a defined time window |
| `P(t)` | Instantaneous power at time t | W | GPU/CPU/host depending on sensor |
| `P_s` | Sampled power at sample s | W | From NVML/DCGM/Zeus/RAPL/etc. |
| `delta_t` | Sampling interval | s | Must be recorded |
| `s` | Sample index | integer | |

**Purpose:** Ground-truth energy measurement.  
**Required metadata:** sensor source, sampling interval, clock sync method, window start/end.

---

## 3. LLM inference formulas

### 3.1 Decode energy approximation (first-order)
**Formula (preferred explicit form)**
`E_token ~= B_active * e_byte + MACs_active * e_mac + E_overhead`

**Equivalent form (if using FLOPs convention)**
`E_token ~= B_active * e_byte + FLOPs_active * e_flop + E_overhead`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `E_token` | Energy per generated token (decode) | J/token | Define prefill/decode scope |
| `B_active` | Bytes of active model data touched per token | bytes | Weights + KV + activations as defined |
| `e_byte` | Effective energy per byte moved/accessed at memory level used | J/byte | Can be blended/hierarchical |
| `MACs_active` | Multiply-accumulate operations performed per token | MAC/token | Preferred when hardware reports MACs |
| `e_mac` | Energy per MAC | J/MAC | Hardware/precision dependent |
| `FLOPs_active` | Floating-point operations per token | FLOP/token | Use only if convention is explicit |
| `e_flop` | Energy per FLOP | J/FLOP | Do not mix with MAC without conversion |
| `E_overhead` | Non-compute/non-memory-movement overhead per token | J/token | Runtime/control/idle share |

**Important clarification (fixes ambiguity):**
- Do **not** use `2 * P_active` unless you define it explicitly.
- If used, write: `FLOPs_active ~= 2 * P_active` for a dense transformer decode approximation (1 multiply + 1 add per weight touch), and state assumptions (dense, no sparsity, excludes attention overhead unless included).

### 3.2 Memory-level energy model
**Formula**
`E ~= sum_l N_bytes_l * e_l + E_compute + P_static * T`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `l` | Memory/interconnect level (SRAM, HBM, DRAM, NVLink, CXL, PCIe, etc.) | label | Must list levels used |
| `N_bytes_l` | Bytes moved/read/written at level l | bytes | Counter-derived or estimated |
| `e_l` | Energy per byte at level l | J/byte | Calibrated/estimated |
| `E_compute` | Compute energy | J | |
| `P_static` | Static/background power during run | W | Idle or baseline component as defined |
| `T` | Runtime duration | s | |

**Purpose:** Connect bytes moved to joules.

### 3.3 KV cache bytes approximation
**Formula**
`B_KV ~= 2 * L * d_kv * b * n_tokens`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `B_KV` | KV cache bytes read/written (approx.) | bytes | Approximation |
| `2` | K and V tensors | dimensionless | If architecture differs, change factor |
| `L` | Number of transformer layers | count | |
| `d_kv` | KV size per token across heads (model-specific) | elements/token/layer | Must define exact dimension convention |
| `b` | Bytes per element | bytes/element | e.g. FP16=2, INT8=1 |
| `n_tokens` | Number of tokens in scope | tokens | Read/written/generated tokens as defined |

**Scope note:** State whether formula is per-token, per-request, or for total cache footprint.

### 3.4 Weight bytes approximation
**Formula**
`B_weights ~= W_m / B_eff + I[cold_load] * W_m`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `B_weights` | Weight bytes attributed to request/batch step | bytes | Scheduling approximation |
| `W_m` | Total weight size of model m | bytes | |
| `B_eff` | Effective number of requests sharing resident weights | requests | >=1 |
| `I[cold_load]` | 1 if model weights must be loaded (cold), else 0 | dimensionless | |
| `m` | Model identifier | label | |

**Purpose:** Penalize cold loads and reward weight reuse/batching.

---

## 4. Gap 1 (J-ROUTE) definitions

### 4.1 Main routing objective
**Formula**
`a*(x) = argmin_{a in A(x)} E[J_total(x,a) | x]  s.t.  P(C(x,a)=1 | x) >= tau`

| Term | Definition | Unit/Type | Notes |
|---|---|---|---|
| `x` | Input request/query | object | Includes prompt/context/task metadata |
| `a` | Candidate action (model or cascade path) | discrete action | |
| `A(x)` | Feasible action set for x | set | Excludes actions violating hard constraints |
| `a*(x)` | Optimal action under objective | action | Oracle/true-optimal form |
| `J_total(x,a)` | End-to-end energy for action a on x | J | Measured or modeled |
| `C(x,a)` | Correct/acceptable outcome indicator | {0,1} | Task-defined |
| `tau` | Minimum acceptable quality threshold | [0,1] or task-specific | Must be fixed before test |

**Interpretation (important):**  
- Ideal form is per-request conditional probability.  
- Practical deployment usually enforces calibrated estimate or marginal risk control over validation distribution.

### 4.2 Cascade expected energy
**Formula**
`E[J_total(x,a)] = sum_{i=1..k} P(reach i | x,a) * E[J_i(x) | x]`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `k` | Number of cascade steps | count | |
| `i` | Step index | integer | |
| `reach i` | Event that step i is executed | event | reach 1 usually = 1 |
| `J_i(x)` | Energy consumed by step i | J | Includes step-specific overhead |

**Assumption:** cost is counted when step executes; no hidden parallel step unless modeled.

### 4.3 Cascade success probability
**Formula**
`P(C=1 | x,a) = sum_{i=1..k} P(reach i, accept i, correct i | x,a)`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `accept i` | Step i output is accepted (no further escalation) | event | Decision rule dependent |
| `correct i` | Step i output is truly correct/acceptable | event | Ground truth / evaluator |
| `reach i, accept i, correct i` | Joint event for successful stop at step i | event | Disjoint across i if cascade stops on accept |

**Assumption:** cascade stops at first accepted answer (unless otherwise specified).

### 4.4 End-to-end energy components
**Formula**
`J_total = J_router + J_prefill + J_decode + J_verify + J_tools + J_retry_or_escalation + J_host_overhead`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `J_router` | Energy used by routing logic/model | J | Must include router inference |
| `J_prefill` | Energy to process input prompt/context | J | |
| `J_decode` | Energy to generate output tokens | J | |
| `J_verify` | Energy for verifier/judge/confidence checks | J | Optional but explicit |
| `J_tools` | Energy for tool calls/retrieval/external actions | J | Include local share; remote share if measurable |
| `J_retry_or_escalation` | Extra energy from retries/escalation | J | Key for cascade realism |
| `J_host_overhead` | CPU/host/runtime overhead attributed to request | J | Avoids GPU-only bias |

**Rule:** If a component is not measurable, set to 0 in calculation but list as "not measured".

### 4.5 Practical calibrated decision rule
**Formula**
`a_hat(x) = argmin_{a in A(x)} J_hat(x,a)  s.t.  p_cal(C=1 | x,a) >= t_tau`

| Term | Definition | Unit/Type | Notes |
|---|---|---|---|
| `a_hat(x)` | Selected action by deployed policy | action | Practical decision |
| `J_hat(x,a)` | Predicted energy for action a on x | J | From profiler/model |
| `p_cal(C=1|x,a)` | Calibrated correctness probability estimate | [0,1] | Post-calibration (e.g., isotonic/temperature) |
| `t_tau` | Decision threshold chosen from calibration data | [0,1] | Tuned to satisfy target quality/risk |

**Calibration requirement:** report calibration method and calibration dataset.

---

## 5. Gap 2 (MDB-Sched) definitions

### 5.1 Main scheduling objective
**Formula**
`min_{pi} E[BytesMoved_hi_cost(pi)]  s.t.  TTFT <= D_TTFT,  TBT <= D_TBT, fairness/queue limits`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `pi` | Scheduling policy | policy | Placement + batching + ordering |
| `BytesMoved_hi_cost(pi)` | Bytes moved on expensive memory paths under policy pi | bytes | "High-cost" levels must be defined |
| `TTFT` | Time to first token | s | Per request |
| `D_TTFT` | TTFT SLO limit | s | |
| `TBT` | Time between tokens (or TPOT) | s/token | Define exact metric |
| `D_TBT` | TBT SLO limit | s/token | |
| `fairness/queue limits` | Anti-starvation/queue constraints | policy constraints | Must be explicit in implementation |

### 5.2 Bytes decomposition
**Formula**
`BytesMoved = B_weights_load + B_KV_read + B_KV_write + B_KV_swap_or_spill + B_activation_spill`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `B_weights_load` | Weight bytes loaded/moved | bytes | |
| `B_KV_read` | KV cache bytes read | bytes | |
| `B_KV_write` | KV cache bytes written | bytes | |
| `B_KV_swap_or_spill` | KV bytes swapped/spilled/reloaded | bytes | |
| `B_activation_spill` | Activation bytes spilled/reloaded | bytes | |

**Rule:** Count only bytes in scope of chosen memory levels; do not mix logical bytes and physical bytes without stating conversion.

### 5.3 Marginal placement score
**Formula**
`deltaB(r,g) = I[cold_model(g)] * W_m + KV_miss(r,g) + Spill(r,g) - PrefixReuse(r,g)`  
`g*(r) = argmin_{g in Feasible(r)} deltaB(r,g)`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `r` | Incoming request | object | |
| `g` | Candidate placement (GPU/instance/queue/batch slot) | object | |
| `deltaB(r,g)` | Estimated extra bytes moved if r placed on g | bytes | Proxy score |
| `I[cold_model(g)]` | Cold-load indicator for model needed by r on g | 0/1 | |
| `KV_miss(r,g)` | Estimated KV bytes not reused locally | bytes | |
| `Spill(r,g)` | Estimated spill/swap bytes due to placement | bytes | |
| `PrefixReuse(r,g)` | Estimated bytes saved by prefix/KV reuse | bytes | |
| `Feasible(r)` | Candidate placements meeting SLO/resource constraints | set | |
| `g*(r)` | Selected placement | object | |

**Important:** `deltaB` is a decision proxy, not exact physical bytes. Validation must compare against measured counters/proxies.

---

## 6. Measurement and evaluation definitions

### 6.1 Metrics
| Metric | Definition | Unit |
|---|---|---|
| `J/request` | Total measured energy per request | J |
| `J/correct` | Energy per correct/accepted answer | J |
| `J/token` | Energy per output token | J/token |
| `bytes/token` | Bytes moved per output token | bytes/token |
| `prefix_reuse` | shared_prefix_tokens / total_prefix_tokens | ratio |
| `violation_rate` | fraction of decisions with realized quality < tau (or task fail) | ratio |
| `TTFT` | time from request submit to first token | s |
| `TBT` | average/inter-token generation time (define exact formula) | s/token |

### 6.2 Causal attribution (Gap 2)
**Formula**
`delta_J ~= e_HBM * delta_B_HBM + P_static * delta_T + delta_E_compute + epsilon`

| Term | Definition | Unit | Notes |
|---|---|---|---|
| `delta_J` | Energy difference vs baseline | J | same workload |
| `delta_B_HBM` | Difference in HBM bytes moved | bytes | measured/estimated |
| `e_HBM` | Energy per HBM byte | J/byte | calibrated estimate |
| `P_static` | Static power | W | |
| `delta_T` | Runtime difference | s | |
| `delta_E_compute` | Compute-energy difference | J | |
| `epsilon` | Residual error | J | unmodeled effects |

**Purpose:** Support causal claim ("energy dropped because bytes moved dropped"), not just correlation.

---

## 7. Assumptions (must be stated in every experiment)

1. Workload and request order are fixed for A/B comparisons unless stated.
2. Model versions and decoding parameters are fixed.
3. Power sensor source and sampling interval are recorded.
4. Any missing metric (e.g., HBM bytes) is explicitly marked "not measured".
5. Laptop-only results are labeled "prototype/simulation", not hardware-validated proof.
6. Quality threshold `tau` and acceptance rule are fixed before evaluation.

---

## 8. Open definitions to finalize before coding

- Exact task acceptance function for Gap 1 (pass@1 / exact match / F1 / judge).
- Whether `TBT` means average TBT or TPOT p95.
- Which memory levels count as "high-cost" for MDB-Sched (HBM+DRAM+remote, etc.).
- How to attribute static/idle power to a request.
- How to handle tool-call energy when tools are remote APIs.
