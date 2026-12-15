# Master Evidence-Based Blueprint (from 52-paper corpus + project artifacts)

## A. What the 52-paper corpus covers (high level, for positioning only)
- Routing/orchestration/cost-quality: RouteLLM, FrugalGPT, CAMO, RouterBench-style routing literature (quality/cost tradeoffs).
- Serving systems: vLLM/PagedAttention, SGLang, prefill/decode disaggregation, KV cache reuse/paging.
- Memory/KV movement: CacheGen, LMCache-related work, cache sharing, offloading, prefix reuse.
- Energy/carbon measurement: TokenPowerBench, LLM CO2/energy measurement papers, workload-aware energy studies.
- Agentic/tool-augmented LLM systems: energy/latency overhead from multi-step agent loops.

## B. What is already solved (in literature) vs what we are solving

| Area | Already solved/covered by prior work | What remains under-specified in our project scope |
|---|---|---|
| Model routing/cascading | Quality-cost routing, preference-based routing, cascading (FrugalGPT/RouteLLM/CAMO) | Routing with explicit calibrated `P(C=1|x,a)>=tau` AND end-to-end energy objective, validated with measured joules |
| Serving throughput/KV management | PagedAttention, RadixAttention/KV reuse, scheduling for throughput/latency | Scheduling objective explicitly minimizing high-cost bytes moved (`BytesMoved_hi_cost`) tied to energy |
| Energy measurement | GPU power/energy measurement frameworks and benchmarks (dataset-level) | Per-request decision-time routing+scheduling using measured energy + bytes counters |
| Memory offload/reuse | Compression/streaming/offloading/prefix caching | Joint routing + memory-distance scheduling under TTFT/TBT SLO constraints |
| Agentic energy | Evidence agentic workflows increase energy/latency | Not solved here; our work is single-request serving decision layer (future extension) |

## C. Our actual contribution (defensible, evidence-backed)
1. **J-ROUTE formulation (design/math):** `a*(x)=argmin E[J_total(x,a)|x]` s.t. `P(C(x,a)=1|x)>=tau`.
2. **MDB-Sched formulation (design/math):** minimize `E[BytesMoved_hi_cost(pi)]` s.t. TTFT/TBT SLOs.
3. **Reproducible proxy/simulation evidence package:** Step 1 simulations, 10k-question corpus cross-check, Ollama 20Q/40 calls, Big Pickle 500Q/1000 calls.
4. **Transparent negative result:** J-ROUTE proxy == always_large on all 500 Big Pickle rows; cascade escalated 493/500 and worsened proxy energy/latency.

## D. What we are NOT claiming (to avoid attack)
- No measured physical joule savings (proxy only).
- No measured HBM/PCIe/NVLink bytes moved.
- No multi-model real deployment (single local model per run; prompt-mode proxies).
- No production end-to-end J-ROUTE+MDB-Sched runtime.
- No superiority claim over SOTA systems without benchmarked A/B measurements.

## E. Verified numbers (source-of-truth)
- J-ROUTE v1: 82,944 total, 67,584 feasible, 15,360 fallback, 0 violations. (`experiments/simulation/results/jroute_math_simulation_summary.json`)
- J-ROUTE v2: 93,312 total, 77,760 feasible, 15,552 fallback, 0 violations. (`experiments/simulation/results/jroute_math_simulation_v2_summary.json`)
- MDB-Sched grid: 768 cases, 768 feasible, 0 violations/fallback, 768/768 bytes saved vs cold, 768/768 proxy-energy saved, 768/768 min-bytes==min-energy. (`experiments/simulation/results/mdbsched_math_simulation_summary.json`)
- MDB-Sched sensitivity v2: 27 cases, 27/27 min-bytes==min-energy, 0 divergence. (`experiments/simulation/results/mdbsched_sensitivity_v2_summary.json`)
- Corpus cross-check: 10,000 questions, 71 corpus items, 710,000 pairs, 276,726 matched (38.9755%) — relevance matching, not correctness. (`experiments/corpus_crosscheck/results/crosscheck_summary.json`)
- Big Pickle: 500 questions, 1,000 real calls, model `opencode/big-pickle`. always_small 0.0178/7.316688J/0.901951s; always_large 0.0051/8.022206J/0.982126s; heuristic_cascade 0.0178/14.356725J/1.763216s; jroute_proxy 0.0051/8.022206J/0.982126s. (`experiments/real_inference/bigpickle/real_inference_summary.json`)
- Ollama: 20 questions, 40 calls, `qwen2.5-coder:3b`; all strategies acc_on_known 0.375. (`experiments/real_inference/ollama/real_inference_summary.json`)

## F. “Best paper” structure to follow (IEEE, human, defensible)
1. Abstract (problem, method, verified evidence, explicit limitations)
2. Introduction (real problem, why now, gap, contributions, what we do NOT claim)
3. Background (physics/serving/KV/TTFT-TBT/energy accounting; equations defined)
4. Related Work (only verified metadata; compare by objective/constraint/evidence)
5. Problem Formulation (notation, assumptions, objective, constraints)
6. System Design (J-ROUTE + MDB-Sched, component status table)
7. Math/Algorithms (derivations, complexity, fallback, calibration)
8. Methodology (environment, scripts, metrics, proxy formula, reproducibility)
9. Results (simulation, cross-check, real runs, negative result, ablation/diagnostics)
10. Discussion (why negative result happened; what it proves/doesn’t)
11. Limitations and Threats to Validity
12. Future Work (measured power/bytes, real multi-model, calibrated p_cal, A/B)
13. Conclusion
14. References (verified)

## G. Figures/tables to include (all evidence-backed)
- Fig: physical->system energy flow; Fig: LLM inference flow.
- Fig: J-ROUTE architecture; Fig: MDB-Sched; Fig: combined architecture.
- Fig: validation workflow; Fig: evidence volume (log scale).
- Fig: J-ROUTE outcome bars; Fig: MDB outcome bars.
- Fig: Big Pickle bars (energy/latency/accuracy); Fig: cross-check pie.
- Table: related-work comparison (objective/constraint/energy/bytes/validation).
- Table: notation; Table: component status (implemented vs proposed).
- Table: question families; Table: JROUTE/MDB results; Table: real-run results; Table: evidence boundary.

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
