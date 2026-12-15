# 02 — Research Gap and Contributions (Stage 3)

**Date:** 2026-12-07  
**Status:** Literature verification is partial (local evidence: existing bib + CAMO PDF + extracted corpus). Full external metadata audit is still required before final reference lock.

## 1. Problem statement (defensible)
LLM serving systems must make two coupled decisions under uncertainty: (1) which inference path/model configuration to use for a request, and (2) how to place/schedule that work given memory locality and latency constraints. Existing work addresses parts of this space (routing/cascading, KV-cache reuse, serving throughput, or energy-aware scaling), but the available project evidence does not show a single evaluated system that jointly enforces a calibrated quality-probability constraint and minimizes end-to-end energy while also using a memory-distance/bytes-moved scheduling objective under TTFT/TBT constraints.

## 2. What existing work appears to cover (needs citation audit)

| Area | Representative works in project materials | What they focus on (as used in draft) | Not the same as this project's target |
|---|---|---|---|
| Cost/quality LLM routing | FrugalGPT, RouteLLM, Unified Routing/Cascading, CAMO | Cost/accuracy/quality tradeoffs, routing/cascading decisions | Not formulated as calibrated `P(C=1|x,a)>=tau` with end-to-end energy-per-request minimization in this project framing |
| LLM serving systems / KV cache | vLLM/PagedAttention, SGLang/RadixAttention | Throughput/latency/memory management/KV reuse | Not a quality-constrained energy routing objective |
| KV/cache locality/memory-aware methods | PEEK, Feather, HAServe, CacheWeaver | Cache reuse/locality/movement reduction | Not integrated with quality-constrained routing objective and end-to-end energy accounting |
| Energy-aware serving/scaling | GreenLLM, VoltanaLLM, DynamoLLM, Aegaeon, MuxServe, Dilu, ServerlessLLM, TokenJoule (as cited in drafts) | Frequency/placement/scaling/energy-aware serving | Different system assumptions; not the same two-method formulation; several claims in alternate drafts were not project-validated |
| Physical/energy foundations | Landauer, CMOS models | Theoretical/engineering energy basis | Not LLM-serving decision algorithms |

## 3. Narrow, defensible gap statement
**Gap (project claim, narrow):** There is a missing, explicitly formulated and reproducibly evaluated decision layer that combines:
1. **Quality-constrained routing** (`P(C=1|x,a) >= tau`) with an energy objective (`E[J_total(x,a)|x]`), and
2. **Memory-distance-first scheduling** (minimize high-cost bytes moved) under TTFT/TBT constraints,
3. with transparent evidence distinguishing measured latency, proxy energy, simulation results, and unvalidated physical energy claims.

This gap must be presented as a **formulation + prototype-evidence gap**, not as a claim that no prior work reduces LLM energy.

## 4. Contributions (what can be honestly claimed)

### Contribution C1 — J-ROUTE formulation (design contribution)
A quality-constrained, energy-aware routing formulation:
- Objective: minimize expected end-to-end inference energy.
- Constraint: calibrated/estimated correctness probability above threshold `tau`.
- Includes cascade expected-energy and success-probability decomposition, fallback rule, and calibration requirement.

**Evidence status:** mathematically specified and simulation-checked for constraint consistency (J-ROUTE v1/v2, 0 violations). **Not** physically validated for energy improvement.

### Contribution C2 — MDB-Sched formulation (design contribution)
A memory-distance-first scheduling formulation:
- Objective: minimize expected high-cost bytes moved.
- Constraints: TTFT/TBT SLOs.
- Includes bytes-moved decomposition, KV-cache footprint approximation, and feasibility-aware placement scoring.

**Evidence status:** simulation/proxy consistency checked (768 grid + 27 sensitivity cases; no violations observed in reported evaluated cases). **Not** validated with real byte counters or measured joules.

### Contribution C3 — Transparent prototype evaluation protocol (evidence contribution)
A reproducible local evaluation package with explicit limitations:
- Step 1 math/PnC simulations (J-ROUTE and MDB-Sched).
- 10k-question deterministic/corpus-lookup question set and 71-item corpus cross-check (relevance matching).
- Real local inference samples (Ollama 20Q/40 calls; Big Pickle 500Q/1000 calls) using a documented proxy energy model.

**Evidence status:** verified artifacts exist. Results are mixed/negative for J-ROUTE proxy improvement and must be reported as such.

## 5. Non-claims (must appear in paper)
- No claim of measured hardware energy reduction.
- No claim of measured HBM/KV byte movement reduction.
- No claim that J-ROUTE outperformed baselines in the Big Pickle proxy run (it matched always-large).
- No claim of production-scale deployment.
- No claim of solved joint global optimization.
- No claim of patent filing/approval.

## 6. How the paper should position novelty
Position novelty as:
> a unified, explicitly constrained formulation linking quality-aware routing and memory-locality-aware scheduling for LLM serving, accompanied by transparent proxy/simulation evidence and a validation plan for physical measurement.

Not as:
> a proven energy-saving serving system.

## Current values / others reached / our targets (comparison)

### Current values (what we have now) — NO target reached yet
- J-ROUTE v1: 82,944 combos, 67,584 feasible, 15,360 fallback, 0 violations (proxy/simulation). Source: `experiments/simulation/results/jroute_math_simulation_summary.json`.
- J-ROUTE v2: 93,312 combos, 77,760 feasible, 15,552 fallback, 0 violations (proxy/simulation). Source: `experiments/simulation/results/jroute_math_simulation_v2_summary.json`.
- MDB-Sched: 768 grid cases, 0 violations/fallbacks; bytes+proxy-energy saved vs cold 768/768; min-bytes==min-energy 768/768. Sensitivity v2: 27/27 min-bytes==min-energy. Source: `experiments/simulation/results/mdbsched_math_simulation_summary.json`, `experiments/simulation/results/mdbsched_sensitivity_v2_summary.json`.
- Cross-check (relevance only): 10,000 questions × 71 corpus rows = 710,000 pairs; 276,726 matched (38.98%). NOT correctness. Source: `experiments/corpus_crosscheck/results/crosscheck_summary.json`.
- Ollama real run (proxy): 20Q/40 calls, `qwen2.5-coder:3b`, M3 8GB. always-large: acc 0.375, 60.768 E_proxy_j, 7.165s; jroute_proxy same as always-large. Source: `experiments/real_inference/ollama/real_inference_summary.json`.
- Big Pickle real run (proxy, negative): 500Q/1000 calls, `opencode/big-pickle`, M3 8GB. always-large: acc 0.0051, 8.022 E_proxy_j, 0.982s; jroute_proxy same as always-large (0 wins/500 same/0 losses); heuristic cascade worse: 14.357 E_proxy_j, 1.763s, 493/500 escalations. Source: `experiments/real_inference/bigpickle/real_inference_summary.json`.
- Physical energy/bytes: **NOT MEASURED** (no NVML/DCGM/RAPL/plug meter, no HBM/PCIe/NVLink bytes counters).

### What others reported (literature reference; different setup, not our result)
- GreenLLM (`2508.16449`): reported up to ~34% total energy reduction (with SLO tradeoff). 
- AFlex (`2608.01891`): reported up to ~49% energy-per-token reduction while satisfying TTFT/TBT SLOs.
- Measured Joules, Learned Routes (`2609.23085`): reported ~23% less mean answer energy (example 1692 J vs 2190 J).
- FrugalGPT (`2305.05176`): reported up to 98% cost reduction / better accuracy at same cost (cost/quality, not physical energy).
- RouteLLM (`2406.18665`): reported >2x cost reduction in some settings (cost/quality).

### Our targets (to reach on best setup; pass/fail gates; do NOT mark achieved until measured)
- Energy/request vs always-large: PASS >=10% lower mean J/request (good >=20%, strong >=30%) measured by DCGM/NVML.
- Quality/accuracy vs always-large: PASS no worse than -1% (or equal).
- TTFT SLO compliance: PASS >=95% (good >=98%, strong >=99%).
- TBT/TPOT SLO compliance: PASS >=95%.
- p95 end-to-end latency vs always-large: PASS <=1.10x.
- Error/timeout rate: PASS <=2%.
- J-ROUTE real multi-model: beats always-large on energy with no quality loss (needs calibrated `p_cal`, real models).
- MDB-Sched real serving: beats default/no-locality on TTFT or energy (cold/warm/prefix/load tests).
- Joint J-ROUTE+MDB-Sched: better than best single baseline on energy with SLOs met (good >=15%).

### Setup limit / stop thresholds (max value to report = last stable successful run before limit)
- SLO limit: TTFT/TBT compliance <95% => stop scaling.
- Reliability: error/timeout >2% => stop.
- GPU memory: OOM / cannot load model/batch => stop.
- Thermal/power: sustained throttling/unstable => stop.
- Runtime: exceeds planned window (2h/8h) => stop.
- Disk/log: free disk <10-20GB or log corruption => stop.
- Reproducibility: same config not reproducible => fix before scaling.
- Scaling rule: double load/size (not fixed 100/200) until a limit is hit.

*Comparison note: paper-reported numbers are from different setups/models/workloads; our current E_proxy_j is not comparable to physical joules.*
