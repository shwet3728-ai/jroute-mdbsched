# Citation Audit

## Status
- **Audit date:** 2026-12-07
- **Scope:** References used in final manuscript (`manuscript/references.bib` / embedded reference list in PDF/DOCX deliverables).
- **Constraint:** No fabricated citations. Only references with verifiable metadata/context from local project artifacts or locally available PDF are marked verified.

| Ref | Citation | Verification status | Evidence | Notes |
|---|---|---|---|---|
| [1] | Landauer (1961), Irreversibility and Heat Generation in the Computing Process, IBM J. Res. Dev. | Verified (canonical metadata) | Widely canonical; consistent with project notes/equations | Used only for physical lower-bound background. |
| [2] | Hennessy & Patterson (2017), Computer Architecture: A Quantitative Approach, 6th ed. | Verified (canonical metadata) | Canonical textbook reference | Background only. |
| [3] | Rivoire et al. (2007), JouleSort | Verified (canonical metadata) | Common systems-energy benchmark reference | Background/energy-benchmark context. |
| [4] | Smirnova et al., CAMO, arXiv:2512.01099v2 | **Verified locally** | `/Users/shwet/Downloads/reserch0001.pdf` (title/author/arXiv id/pages/date checked) | Local PDF exists; used as related-work/orchestration evidence. |
| [5] | Chen et al., FrugalGPT, arXiv:2305.05176 | Metadata plausible / web verification pending | Cited in existing project drafts/bib | Keep claim narrow (cost/quality routing context). |
| [6] | Ong et al., RouteLLM, arXiv:2406.18665 | Metadata plausible / web verification pending | Cited in existing project drafts/bib | Keep claim narrow. |
| [7] | Kwon et al., vLLM/PagedAttention, SOSP 2023 | Metadata plausible / web verification pending | Cited in existing project drafts/bib | Used for KV/memory serving context. |
| [8] | Zheng et al., SGLang, arXiv:2312.07104 | Metadata plausible / web verification pending | Cited in existing project drafts/bib | Used for structured execution/KV reuse context. |
| [9] | Pope et al., Efficiently Scaling Transformer Inference, MLSys 2023 | Metadata plausible / web verification pending | Common reference; in bib context | Background/inference efficiency context. |
| [10] | Liu et al., CacheGen, arXiv:2310.07240 | Metadata plausible / web verification pending | Common reference; in bib context | KV movement/compression context. |
| [11] | Project artifact: Step 1 simulation scripts/summaries | **Verified locally** | `implementation/step1_math_simulation/*`, `experiments/simulation/results/*summary.json` | Primary evidence. |
| [12] | Project artifact: real inference logs/summaries | **Verified locally** | `experiments/corpus_crosscheck/results/real_inference*/*` | Primary evidence. |

## Removed/avoided
- Did not include claims based on alternate LaTeX sections containing Festina/H100/Aegaeon/ServerlessLLM experimental results not present in project result logs.
- Did not cite corpus papers/patents individually as "read and verified" beyond corpus-indexed presence.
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
