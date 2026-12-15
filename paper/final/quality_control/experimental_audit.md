# Experimental Audit

## Verified numbers (must match manuscript)
- J-ROUTE v1: 82944 total, 67584 feasible, 15360 fallback, 0 violations. Source: `experiments/simulation/results/jroute_math_simulation_summary.json`.
- J-ROUTE v2: 93312 total, 77760 feasible, 15552 fallback, 0 violations. Source: `experiments/simulation/results/jroute_math_simulation_v2_summary.json`.
- MDB-Sched grid: 768 total, 768 feasible, 0 violations/fallback, bytes_saved_vs_cold 768, energy_saved_vs_cold 768, min_bytes==min_energy 768. Source: `experiments/simulation/results/mdbsched_math_simulation_summary.json`.
- MDB-Sched sensitivity v2: 27 total, 27/27 min_bytes==min_energy, 0 divergence, 0 violations. Source: `experiments/simulation/results/mdbsched_sensitivity_v2_summary.json`.
- Cross-check: 10000 questions, 71 corpus items, 710000 pairs, 276726 matched. Source: `experiments/corpus_crosscheck/results/crosscheck_summary.json`.
- Big Pickle: 500 questions, 1000 calls, model opencode/big-pickle. Source: `experiments/real_inference/bigpickle/real_inference_summary.json`.
- Big Pickle metrics: always_small acc_known 0.017811704834605598, E_proxy 7.316688, latency 0.901951; always_large 0.005089058524173028, 8.022206, 0.982126; heuristic_cascade 0.017811704834605598, 14.356725, 1.763216; jroute_proxy 0.005089058524173028, 8.022206, 0.982126.
- Ollama: 20 questions, 40 calls, qwen2.5-coder:3b. Source: `experiments/real_inference/ollama/real_inference_summary.json`.

## Critical interpretation checks
- J-ROUTE `jroute_proxy` identical to `always_large` in all 500 Big Pickle rows: **PASS (reported)**.
- Big Pickle cascade escalation 493/500: **PASS (reported)**.
- Energy is proxy-only: **PASS (labeled everywhere)**.
- Cross-check is relevance match, not correctness: **PASS**.
- No NVML/DCGM/HBM measurement: **PASS**.
- No unsupported Festina/H100/Aegaeon experiment claims included: **PASS**.

## Risk notes
- The old "768/795 unresolved" phrasing is ambiguous; manuscript now states 768 grid + 27 sensitivity = 795 reported case evaluations and explicitly does not claim unresolved cases passed.
- Reference metadata for some related-work entries remains pending external verification (except CAMO local PDF and local project artifacts).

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
