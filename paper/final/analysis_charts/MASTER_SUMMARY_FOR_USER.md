# Master summary (evidence-first)

## Merged corpus
- Merged 52 paper PDFs into: `data/literature/pdfs/ALL_PAPERS_MERGED.pdf` (858 pages, 82.87 MB).

## What is already solved (literature context)
- **Routing/cascading:** FrugalGPT / RouteLLM / CAMO-style work shows cost-quality routing/orchestration is possible.
- **Serving/KV efficiency:** vLLM (PagedAttention), SGLang, CacheGen show KV/memory/execution optimizations reduce serving bottlenecks.
- **Energy measurement:** TokenPowerBench / energy-CO2 papers show inference energy varies by model/workload/phase and must be measured.
- **Agentic overhead:** agent workflow papers show multi-step loops can increase energy/latency.

## What this project is building (our gap)
A narrow, auditable formulation combining:
1. **J-ROUTE**: minimize expected end-to-end energy subject to `P(C(x,a)=1|x) >= tau` (quality-constrained routing).
2. **MDB-Sched**: minimize expected high-cost bytes moved subject to TTFT/TBT SLOs (memory-distance-first scheduling).

## What is NOT solved / NOT claimed (important)
- No physical joule savings measured (proxy only: `E_proxy = P_idle*latency + k_in*n_in + k_out*n_out`, 8/0.005/0.02).
- No HBM/PCIe/NVLink byte counters measured.
- No multi-model real deployment (single local model per run; prompt-mode proxies).
- No end-to-end deployed J-ROUTE+MDB-Sched system.
- Big Pickle result is negative for J-ROUTE proxy: identical to always-large in all 500 rows.

## Verified source-of-truth numbers
- J-ROUTE v1: 82,944 total, 67,584 feasible, 15,360 fallback, 0 violations.
- J-ROUTE v2: 93,312 total, 77,760 feasible, 15,552 fallback, 0 violations. (Total 176,256)
- MDB-Sched grid: 768 cases, 768 feasible, 0 violations/fallback, 768/768 bytes saved vs cold, 768/768 proxy-energy saved, 768/768 min-bytes==min-energy.
- MDB-Sched sensitivity v2: 27 cases, 27/27 min-bytes==min-energy, 0 divergence.
- Cross-check: 10,000 questions × 71 corpus items = 710,000 pairs; 276,726 matched (38.9755%) = relevance match, not correctness.
- Big Pickle: 500 questions, 1,000 real calls (`opencode/big-pickle`, M3 8GB). always_small 0.0178 / 7.316688J / 0.901951s; always_large 0.0051 / 8.022206J / 0.982126s; heuristic_cascade 0.0178 / 14.356725J / 1.763216s; jroute_proxy 0.0051 / 8.022206J / 0.982126s.
- Ollama: 20 questions, 40 calls (`qwen2.5-coder:3b`), all strategies acc_on_known 0.375.

## New analysis visuals generated (from verified numbers)
- `manuscript/figures/fig11_evidence_volume.png/.pdf`
- `manuscript/figures/fig12_crosscheck_pie.png/.pdf`
- `manuscript/figures/fig13_bigpickle_bars.png/.pdf`
- `manuscript/figures/fig14_jroute_outcomes.png/.pdf`
- `manuscript/figures/fig15_mdbsched_outcomes.png/.pdf`
- `analysis_charts/VERIFIED_COMPARISON_MATRIX.csv`
- `analysis_charts/MASTER_EVIDENCE_BASED_PAPER_BLUEPRINT.md`

## Final paper outputs (IEEE, updated)
- PDF: `paper/final/pdf/Energy_Efficient_LLM_Serving.pdf` (TeX-compiled)
- DOCX: `paper/final/editable/Energy_Efficient_LLM_Serving.docx`
- LaTeX: `paper/final/manuscript/main.tex`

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
