# 01 — Research Evidence Register (Stage 2)

**Date:** 2026-12-07  
**Rule:** Every important claim used in the final manuscript must be mapped to evidence and classified. No silent upgrades from proxy/simulation to measured physical truth.

## Classification legend
- **M** = Directly measured (instrumented/observed measurement)
- **O** = Experimentally observed (real run output, but metric may be proxy-derived)
- **S** = Simulation-derived / proxy-model computed
- **D** = Mathematically derived / analytically defined
- **L** = Literature-supported (must be citation-verified before final manuscript)
- **P** = Proposed but not implemented
- **N** = Not yet validated / unsupported

## A. Core research claims

| ID | Claim / statement | Class | Evidence source(s) | Manuscript use | Notes / required caveat |
|---|---|---|---|---|---|
| E-001 | Project investigates energy-efficient LLM serving via routing + memory-locality scheduling. | P/D | `paper/research_paper.md`, `paper/main.tex`, notes | Intro/Problem | Framing claim; must be tied to evidence. |
| E-002 | J-ROUTE objective: `a*(x)=argmin_{a in A(x)} E[J_total(x,a)|x]` s.t. `P(C(x,a)=1|x) >= tau`. | D | `notes/definitions-and-assumptions.md`, `paper/research_paper.md`, scripts | Problem/Math | Mathematical formulation; not an empirical result. |
| E-003 | MDB-Sched objective: `min_pi E[BytesMoved_hi_cost(pi)]` s.t. TTFT/TBT SLOs. | D | `notes/definitions-and-assumptions.md`, Step 1 report | Problem/Math | Mathematical formulation. |
| E-004 | J-ROUTE v1: 82,944 total combinations, 67,584 feasible, 15,360 fallback, 0 constraint/math violations. | S | `experiments/simulation/results/jroute_math_simulation_summary.json`, `notes/step1-math-check-report.md` | Results | Simulation/PnC parameter sweep; not real requests. |
| E-005 | J-ROUTE v2: 93,312 total combinations, 77,760 feasible, 15,552 fallback, 0 violations. | S | `experiments/simulation/results/jroute_math_simulation_v2_summary.json`, Step 1 report | Results | Same caveat. |
| E-006 | J-ROUTE v1+v2 total 176,256 combinations (sum). | S/D | Derived from E-004/E-005 | Results | Arithmetic sum; label as simulated combinations. |
| E-007 | In simplified J-ROUTE simulations, chosen action type was single in all tested cases (no cascade selected). | S | J-ROUTE v1/v2 summaries (`chosen_action_type_counts`) | Results/Discussion | Important negative/limiting finding. |
| E-008 | MDB-Sched grid: 768 total cases, 768 feasible, 0 fallback, 0 violations. | S | `experiments/simulation/results/mdbsched_math_simulation_summary.json` | Results | Proxy simulation. |
| E-009 | MDB-Sched grid: bytes saved vs cold baseline 768/768; proxy energy saved vs cold baseline 768/768; min-bytes==min-energy 768/768. | S | MDB-Sched summary JSON | Results | Proxy model result; not hardware energy. |
| E-010 | MDB-Sched sensitivity v2: 27 cases, min-bytes==min-energy 27/27, no divergence observed. | S | `experiments/simulation/results/mdbsched_sensitivity_v2_summary.json` | Results/Limitations | Small constructed set. |
| E-011 | "MDB-Sched evaluated 768 out of 795 reported cases; 27 unresolved/unaccounted" (project framing). | S/O (reporting) | `docs/notes/work-log.md`, `notes/source_inventory.json`, summaries | Abstract/Results/Limitations | Must be explained carefully: 768 grid + 27 sensitivity = 795 total cases reported across runs; "unresolved within 795-case test set" as previously phrased is ambiguous. Manuscript must state exact provenance. |
| E-012 | 10,000 questions generated with validation type/expected values or corpus lookup. | O/S | `experiments/corpus_crosscheck/results/questions_10k_summary.json`, `scripts/experiments/generate_10k_questions.py` | Method | Generated dataset; deterministic by script. |
| E-013 | Question families/directions: 14 families, 5 directions (2,000 each). | O/S | `questions_10k_summary.json` | Method | Script-generated. |
| E-014 | Corpus cross-check: 10,000 questions × 71 corpus items = 710,000 pairs; 276,726 matched. | S | `experiments/corpus_crosscheck/results/crosscheck_summary.json` | Results | Keyword/topic/concept relevance matching. |
| E-015 | Match means concept-keyword or topic-keyword relevance (>=2 topic hits for non-corpus families), not correctness. | S/D | `scripts/experiments/crosscheck_questions_corpus.py`, crosscheck summary note | Method/Results | Critical caveat. |
| E-016 | Corpus has 71 items: 52 papers, 19 patents. | O | `data/metadata/corpus_index.json` | Method/Results | Verified by counting rows. |
| E-017 | Ollama real-inference sample: 20 questions, 40 real LLM calls, model `qwen2.5-coder:3b`, MacBook Air M3 8GB. | O | `experiments/real_inference/ollama/real_inference_summary.json`, `notes/real-inference-run-status.md` | Method/Results | Real local model calls observed/logged. |
| E-018 | Ollama routing proxy results (all-small/large/cascade/jroute): accuracy_on_known 0.375, n=20; energies/latencies as recorded. | O (proxy metric) | `experiments/real_inference/ollama/real_inference_summary.json` | Results | Small sample; one model; prompt-mode proxy. |
| E-019 | Big Pickle real-inference sample: 500 questions, 1,000 real LLM calls, model `opencode/big-pickle`, M3 8GB. | O | `experiments/real_inference/bigpickle/real_inference_summary.json`, 500-line log | Method/Results | Real local calls logged. |
| E-020 | Big Pickle routing metrics: always_small (n=500, acc_on_known=0.0178, E_proxy=7.316688 J, latency=0.901951 s); always_large (0.0051, 8.022206, 0.982126); heuristic_cascade (0.0178, 14.356725, 1.763216); jroute_proxy (0.0051, 8.022206, 0.982126). | O (proxy metric) | Big Pickle summary JSON | Results | Proxy energy; narrow correctness metric. |
| E-021 | `jroute_proxy` is identical to `always_large` for all 500 Big Pickle rows. | O | Big Pickle log analysis (500/500 identical; chosen large 500/500) | Results/Discussion | Must not be presented as improvement. |
| E-022 | Heuristic cascade escalated to large in 493/500 cases and stayed small in 7/500 cases (Big Pickle). | O | Big Pickle log analysis (`cascade_paths`) | Results/Discussion | Explains latency/energy overhead. |
| E-023 | `accuracy_on_known` uses only rows where correctness is not None/unknown; Big Pickle had 393 known + 107 unknown per direction (corpus_lookup). | O/D | Big Pickle log analysis + script logic | Method/Results | Definition must be explicit. |
| E-024 | Energy proxy formula: `E_proxy = P_idle*latency_s + K_in*input_tokens_proxy + K_out*output_tokens_proxy`, with P_idle=8.0, K_in=0.005, K_out=0.02. | D/S (implementation) | `run_real_llm_sample.py`, `run_real_llm_sample_bigpickle.py` | Method/Results | Proxy estimate, not calibrated physical joules. |
| E-025 | "Small/large" in local experiments are prompt-mode proxies, not different model sizes. | O/D | Both run scripts, summaries | Method/Limitations | Critical limitation. |
| E-026 | No NVML/DCGM/NVIDIA GPU/HBM byte-counter measurements were collected on M3. | O | Work logs, run status, summaries, environment | Method/Limitations | Absolute constraint. |
| E-027 | No physical end-to-end joule measurement was collected. | N (for physical claim) | Absence in results; proxy scripts | Limitations | Do not claim measured energy reduction. |
| E-028 | Landauer limit `E_min >= k_B*T*ln(2)` is a physical lower bound. | L/D | Physics literature; definitions doc | Background | Must cite standard source; not measured. |
| E-029 | CMOS switching/dynamic power equations `E_switch ~ C*V^2`, `P_dyn = alpha*C*V^2*f`. | L/D | Standard CMOS/architecture literature | Background | Engineering approximations. |
| E-030 | Related works (FrugalGPT, RouteLLM, vLLM, SGLang, CAMO, etc.) exist and are relevant. | L | `paper/references.bib`, local CAMO PDF | Related Work | **Metadata/citation audit required** before final claims. |
| E-031 | CAMO reference PDF exists locally (`/Users/shwet/Downloads/reserch0001.pdf`, arXiv:2512.01099v2). | O | Local file + pdfinfo | Related Work/format reference | Verified local source. |
| E-032 | Two-tier Festina/EWR/H100/Aegaeon/ServerlessLLM experimental system described in alternate section files was actually implemented/evaluated in this project. | N / contradicted | Alternate section files conflict with results/logs; no such result files | Must exclude | **Do not include as this project's results.** |
| E-033 | J-ROUTE and MDB-Sched were implemented as production runtime modules in this repository. | P/N | `implementation/step3_jroute` and `step4_mdbsched` empty; no runtime system code | Architecture/Implementation | Manuscript must say "proposed/design + simulation/proxy evaluation", not deployed system. |
| E-034 | Combined J-ROUTE+MDB-Sched system was evaluated end-to-end on real serving workload. | N | No end-to-end system results; step3/4 empty | Limitations | Future work. |
| E-035 | A/B bytes-vs-joules physical report was produced. | N | IMPL-009 planned; no results | Limitations | Not done. |
| E-036 | Patent draft exists with 2 method claims (routing + memory-distance-first scheduling). | O | `patent/patent_draft.md/pdf/docx` | Separate artifact | Draft only; not filed. |
| E-037 | Cross-check "match rate" 38.98% (276,726/710,000). | S/D | Crosscheck summary | Results | Can be reported as match proportion; not accuracy. |
| E-038 | Big Pickle/Ollama runs measured real wall-clock latency. | M/O | Logs (`latency_s` from timers around process calls) | Method/Results | Latency measured locally by script timer; still environment-specific. |
| E-039 | Token counts used in proxy are token proxies from whitespace-split word counts (`max(1,len(...split()))`), not tokenizer token counts. | D/O | Scripts | Method/Limitations | Important proxy limitation. |
| E-040 | The 10k questions include corpus-lookup questions whose "expected_resolved" is computed by crosscheck script. | D/S | `generate_10k_questions.py`, `crosscheck_questions_corpus.py` | Method | Not human-labeled ground truth. |

## B. Evidence gaps blocking strong claims

| Gap ID | Missing evidence | Impact | Manuscript handling |
|---|---|---|---|
| G-001 | No direct hardware power/energy measurements (NVML/DCGM/RAPL ground truth for GPU serving). | Cannot claim real energy reduction. | Report proxy only; label limitation/future work. |
| G-002 | No HBM/DRAM/NVLink/PCIe byte counters. | Cannot claim measured bytes moved. | Report modeled/proxy bytes only. |
| G-003 | No real multi-model (small/medium/large) deployment. | Cannot validate routing across actual models. | Report prompt-mode proxy limitation. |
| G-004 | No implemented runtime J-ROUTE/MDB-Sched serving system. | Cannot claim system performance. | Frame as proposed architecture + simulation/proxy evaluation. |
| G-005 | No statistical repeats/confidence intervals. | Cannot claim significance/generalization. | Report descriptive results only. |
| G-006 | MDB-Sched 27-case accounting ambiguity in original framing. | Risk of overclaim. | Explain exact 768 grid + 27 sensitivity composition. |
| G-007 | Citation metadata not fully audited for all 21+ references. | Risk of incorrect bibliography. | Perform citation audit before final references. |
| G-008 | No real quality calibration model (`p_cal`) trained/evaluated. | J-ROUTE calibration is proposed, not validated. | Mark as proposed/future validation. |
| G-009 | No TTFT/TBT production trace measurements. | MDB-Sched SLO compliance not empirically measured. | Simulation-only. |
| G-010 | No end-to-end combined system experiment. | Cannot claim joint benefit. | Present as complementary design hypothesis/proposed integration. |

## C. Stage 2 conclusion
- Evidence register completed.
- The project has **verified simulation/proxy evidence** for mathematical consistency and small local proxy runs, but **no physical hardware energy validation**.
- Manuscript must preserve this distinction in abstract, results, discussion, limitations, and conclusion.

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
