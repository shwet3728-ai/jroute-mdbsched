# Target Progress Tracker (Separate File)

**Project:** Energy-Efficient LLM Serving (J-ROUTE + MDB-Sched)  
**Date created:** 2026-12-15  
**Purpose:** Track **target vs current reached** for every setup/phase. Update this file on every setup/run.  
**Rule:** No fake values. Only write measured/logged values. If not measured, write `NOT MEASURED`.

---

## Pre-Flight (before Phase 0) — must do before any update/run

| Check | What to do before Phase 0 / any setup run | PASS condition |
|---|---|---|
| PF-1 | Work in correct folder: `/Users/shwet/Device-A/research/energy-efficient-ai/` | `pwd` confirmed |
| PF-2 | Do not overwrite old evidence; create timestamped run folder | New run folder created |
| PF-3 | Record machine/setup track (Track A=laptop proxy, Track B=A100/Linux real measurement) | Setup written in log |
| PF-4 | Confirm tools/models/counters available for this setup | Tool check saved |
| PF-5 | Create/update run tracking row before running | Tracking row exists |
| PF-6 | Know stop rules (SLO <95%, errors >2%, OOM, thermal, runtime, disk <10-20GB) | Stop rule acknowledged |
| PF-7 | Know evidence rules (no NVML/RAPL/meter = no measured joules; no counters = no real bytes moved) | Evidence rule acknowledged |

---

- Future setup/missing-tools record: `paper/final/verification_report/REQUIRED_SETUP_AND_TOOLS.md`

## How to update this tracker (when target is crossed)

1. After every run/setup, update the row's **Current Reached (ours)** with the measured value + run ID/date.
2. Compare **Current Reached** with **Target (PASS)**.
3. If target is crossed/passed:
   - Set **Status** = `CROSSED / REACHED`.
   - Set **Crossed Target?** = `YES`.
   - Fill **Date crossed** and **Evidence/Run ID**.
   - Add note: what setup/config achieved it.
4. If improved but not crossed: set **Status** = `IN PROGRESS` and keep **Crossed Target?** = `NO`.
5. If not run/measured: keep **Status** = `NOT STARTED` or `BLOCKED` and **Current Reached** = `NOT MEASURED`.
6. Never mark crossed without evidence file/log.

---

## Main Target vs Reached Table (update on every setup)

| ID | Setup/Phase | Metric | Baseline (others/reference, different setup) | Our Target (PASS) | Current Reached (ours) | Status | Crossed Target? | Date crossed | Evidence / Run ID | Notes / Next action |
|---|---|---|---|---|---|---|---|---|---|---|
| T01 | Phase 1 (simulation) J-ROUTE v1 | Constraint/math violations | N/A (internal consistency check) | 0 violations | 0 violations (82,944 combos; 67,584 feasible; 15,360 fallback) | REACHED (simulation/proxy) | YES | 2026-12-06 | `experiments/simulation/results/jroute_math_simulation_summary.json` | Simulation only; not physical energy saving. |
| T02 | Phase 1 (simulation) J-ROUTE v2 | Constraint/math violations | N/A | 0 violations | 0 violations (93,312 combos; 77,760 feasible; 15,552 fallback) | REACHED (simulation/proxy) | YES | 2026-12-06 | `experiments/simulation/results/jroute_math_simulation_v2_summary.json` | Simulation only. |
| T03 | Phase 1 (simulation) MDB-Sched grid | Feasibility/violations | N/A | 0 violations | 0 violations (768 cases; bytes+proxy-energy saved vs cold 768/768; min-bytes==min-energy 768/768) | REACHED (simulation/proxy) | YES | 2026-12-06 | `experiments/simulation/results/mdbsched_math_simulation_summary.json` | Proxy only; no real bytes counters. |
| T04 | Phase 1 (simulation) MDB-Sched sensitivity v2 | Min-bytes aligns with min-energy | N/A | No unexplained divergence | 27/27 min-bytes == min-energy (0 divergence, 0 violations) | REACHED (simulation/proxy) | YES | 2026-12-06 | `experiments/simulation/results/mdbsched_sensitivity_v2_summary.json` | Small constructed sensitivity set. |
| T05 | Phase 2 (corpus cross-check) | Question×corpus relevance coverage | N/A | Evidence-backed relevance map (no correctness claim) | 10,000 × 71 = 710,000 pairs; 276,726 matched (38.98%) | REACHED (relevance-match only) | YES | 2026-12-06 | `experiments/corpus_crosscheck/results/crosscheck_summary.json`; `paper/final/verification_report/questions_10k_x_71_corpus_verification.md` | Relevance match, NOT correctness. |
| T06 | Phase 2 (local real run) Ollama proxy | Real local inference evidence logged | N/A | Log real run (no fake) | 20 questions / 40 calls; `qwen2.5-coder:3b`; M3 8GB; always-large 60.768 E_proxy_j, 7.165s, acc 0.375; jroute_proxy same as always-large | REACHED (run logged, proxy only) | YES | 2026-12-06 | `experiments/real_inference/ollama/real_inference_summary.json` | Proxy energy; prompt-mode small/large; not physical target. |
| T07 | Phase 2 (local real run) Big Pickle proxy | Real local inference evidence logged | N/A | Log real run (no fake) | 500 questions / 1,000 calls; `opencode/big-pickle`; M3 8GB; always-large 8.022 E_proxy_j, 0.982s, acc 0.0051; jroute_proxy same as always-large (0 wins/500 same/0 losses); cascade worse 14.357 E_proxy_j, 1.763s, 493/500 escalations | REACHED (run logged, proxy only; negative J-ROUTE) | YES | 2026-12-06 | `experiments/real_inference/bigpickle/real_inference_summary.json` | Negative result must be kept. Proxy only. |
| T08 | Best setup (real measurement) | Physical energy per request vs always-large | GreenLLM ~34% total energy reduction (reported, different setup); AFlex ~49% energy/token (reported); CAMO/energy-routing ~23% mean answer energy (reported) | PASS >=10% lower mean J/request (good >=20%, strong >=30%) | NOT MEASURED (no NVML/DCGM/RAPL/meter joules) | NOT REACHED / BLOCKED | NO | - | - | Need A100+DCGM (or equivalent power meter) real measurement. |
| T09 | Best setup (real measurement) | Quality/accuracy vs always-large | Routing papers report cost/quality tradeoffs (FrugalGPT/RouteLLM; different metric) | PASS no worse than -1% (or equal) | NOT MEASURED on real multi-model routing | NOT REACHED / BLOCKED | NO | - | - | Need real multi-model setup + labeled/scored benchmark. |
| T10 | Best setup (real serving) | TTFT SLO compliance | AFlex reports TTFT/TBT SLO satisfaction (reported, different setup) | PASS >=95% (good >=98%, strong >=99%) | NOT MEASURED | NOT REACHED / BLOCKED | NO | - | - | Need vLLM/serving stack TTFT logs. |
| T11 | Best setup (real serving) | TBT/TPOT SLO compliance | AFlex reports TTFT/TBT SLO satisfaction (reported) | PASS >=95% (good >=98%, strong >=99%) | NOT MEASURED | NOT REACHED / BLOCKED | NO | - | - | Need vLLM/serving stack TBT/TPOT logs. |
| T12 | Best setup (real serving) | p95 end-to-end latency vs always-large | No project baseline yet | PASS <=1.10x always-large | NOT MEASURED | NOT REACHED / BLOCKED | NO | - | - | Measure on same workload. |
| T13 | Best setup (real routing) | J-ROUTE real multi-model gain | FrugalGPT/RouteLLM show routing/cascade gains (cost/quality; different setup) | PASS: beats always-large on energy with no quality loss | NOT MEASURED (current run used 1 model prompt-modes; jroute_proxy=no gain) | NOT REACHED | NO | - | `experiments/real_inference/bigpickle/real_inference_summary.json` (negative proxy result) | Need 2-3 real models + calibrated p_cal + real energy. |
| T14 | Best setup (real scheduling) | MDB-Sched real serving gain | GreenLLM/AFlex show energy/SLO gains (different methods/setup) | PASS: beats default/no-locality on TTFT or energy | NOT MEASURED (simulation only) | NOT REACHED / BLOCKED | NO | - | `experiments/simulation/results/mdbsched_math_simulation_summary.json` (proxy) | Need real KV/TTFT/TBT/bytes-moved evidence. |
| T15 | Best setup (joint system) | J-ROUTE + MDB-Sched end-to-end gain | No direct comparable joint baseline in this project | PASS: better than best single baseline on energy with SLOs met (good >=15%) | NOT MEASURED (no joint runtime) | NOT REACHED / BLOCKED | NO | - | - | Build/run joint runtime after T08-T14 measurement setup. |
| T16 | Best setup (reliability/limit) | Error/timeout rate during scaling | N/A | PASS <=2% (good <=1%) | NOT MEASURED for large-scale real setup | NOT STARTED | NO | - | - | Record per run while scaling to setup limit. |
| T17 | Best setup (scale limit) | Max stable scale reached (no arbitrary 100/200 cap) | N/A | Reach setup limit and record last stable run | Current known stable local logs: Ollama 20Q/40 calls; Big Pickle 500Q/1000 calls | IN PROGRESS (local proxy only) | NO | - | real_inference summaries/logs | Scale by doubling until OOM/thermal/runtime/SLO/error limit; record max stable. |

---

## Setup-wise Update Log (add new row every run)

| Date | Setup/Track | Machine | Phase/Test | Config (model/size/seed) | Result (reached value) | Target checked | Crossed? | Evidence path | Stop reason / notes |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-06 | Track A (local laptop proxy) | MacBook Air M3 8GB | J-ROUTE simulation v1 | Cartesian-product v1 | 82,944 combos, 0 violations | T01 | YES | `experiments/simulation/results/jroute_math_simulation_summary.json` | Simulation/proxy only |
| 2026-12-06 | Track A (local laptop proxy) | MacBook Air M3 8GB | J-ROUTE simulation v2 | Cartesian-product v2 | 93,312 combos, 0 violations | T02 | YES | `experiments/simulation/results/jroute_math_simulation_v2_summary.json` | Simulation/proxy only |
| 2026-12-06 | Track A (local laptop proxy) | MacBook Air M3 8GB | MDB-Sched simulation | grid+sensitivity | 768 grid + 27 sensitivity, 0 violations | T03,T04 | YES | `experiments/simulation/results/mdbsched_math_simulation_summary.json` | Proxy only |
| 2026-12-06 | Track A (local laptop proxy) | MacBook Air M3 8GB | Cross-check | 10k questions x 71 corpus rows | 710,000 pairs, 276,726 matched (38.98%) | T05 | YES | `experiments/corpus_crosscheck/results/crosscheck_summary.json` | Relevance match, not correctness |
| 2026-12-06 | Track A (local laptop proxy) | MacBook Air M3 8GB | Real inference Ollama | qwen2.5-coder:3b, n=20, 40 calls | always-large 60.768 E_proxy_j, 7.165s, acc 0.375; J-ROUTE same | T06 | YES (run logged) | `experiments/real_inference/ollama/real_inference_summary.json` | Proxy energy only |
| 2026-12-06 | Track A (local laptop proxy) | MacBook Air M3 8GB | Real inference Big Pickle | opencode/big-pickle, n=500, 1000 calls | J-ROUTE no gain (same as always-large), cascade worse 14.357 E_proxy_j | T07,T13 | YES (run logged) / NO (target T13) | `experiments/real_inference/bigpickle/real_inference_summary.json` | Negative result; proxy only |

---

## Quick status summary (current)

- **Reached (proxy/simulation/logged):** T01-T07
- **Not reached / blocked (needs real setup):** T08-T12, T14-T15
- **Not reached (negative/no gain):** T13
- **In progress:** T17 (only local proxy scale logged so far)
- **Main missing setup for real targets:** A100/Linux + NVML/DCGM + vLLM + 2-3 real models + real TTFT/TBT/KV/power logs
