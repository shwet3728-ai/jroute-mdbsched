# Targets, Baselines, and Setup Thresholds (Comparison Sheet)

**Date:** 2026-12-15  
**Purpose:** Put all main comparison values in one place: what we currently have, what others reported, what our target is, and when to stop (setup limit).  
**Rule:** No fake values. Do not claim a target as achieved unless measured and logged.

---

## 0) Pre-Flight (before Phase 0) — what should be done first

Do this before any phase/run (even before Phase 0 in the execution plan):

| Check | What to do | PASS condition |
|---|---|---|
| PF-1 Correct folder | Work in `/Users/shwet/Device-A/research/energy-efficient-ai/` | `pwd` shows project path |
| PF-2 No-fake rule | Do not fake joules/bytes/claims; do not overwrite old evidence | Team/person confirms rules |
| PF-3 Machine record | Record OS/CPU/RAM/GPU/disk | Machine spec saved in run notes |
| PF-4 Setup track | Choose Track A (laptop proxy) or Track B (A100/Linux real-measurement setup) | Track written down |
| PF-5 Tool check | Check Python + runtime tools + measurement tools (NVML/DCGM/vLLM if Track B) | Available tools listed |
| PF-6 Run folder + tracking sheet | Create timestamped run folder and tracking CSV/MD row template | Folder + sheet exist |
| PF-7 Baseline known | Read current values and targets below | Person knows targets are NOT reached |
| PF-8 Stop thresholds known | Read stop rules (SLO<95%, errors>2%, OOM, thermal, runtime, disk) | Person knows when to stop |

---

## 1) Current values (what we have now) — NO "target reached" yet

These are actual project values. Most are **proxy/simulation**, not physical hardware energy.

| Area | Current value (our result) | Evidence | Status |
|---|---|---|---|
| J-ROUTE v1 simulation | 82,944 total combinations, 67,584 feasible, 15,360 fallback, **0 constraint/math violations** | `experiments/simulation/results/jroute_math_simulation_summary.json` | Proxy/simulation |
| J-ROUTE v2 simulation | 93,312 total combinations, 77,760 feasible, 15,552 fallback, **0 constraint/math violations** | `experiments/simulation/results/jroute_math_simulation_v2_summary.json` | Proxy/simulation |
| J-ROUTE v1+v2 | 176,256 total simulated combinations, 0 violations | v1+v2 summaries | Proxy/simulation |
| MDB-Sched grid simulation | 768 grid cases, 768 feasible, 0 violations/fallbacks; bytes saved vs cold 768/768; proxy energy saved vs cold 768/768; min-bytes==min-energy 768/768 | `experiments/simulation/results/mdbsched_math_simulation_summary.json`, `experiments/simulation/results/mdbsched_math_simulation.csv` | Proxy/simulation |
| MDB-Sched sensitivity v2 | 27 cases, **27/27 min-bytes == min-energy**, 0 divergence, 0 violations | `experiments/simulation/results/mdbsched_sensitivity_v2_summary.json`, `experiments/simulation/results/mdbsched_sensitivity_v2.csv` | Proxy/simulation |
| Cross-check (relevance only) | 10,000 questions × 71 corpus rows = 710,000 pairs; **276,726 matched (38.98%)**; keyword/topic relevance match, NOT correctness | `experiments/corpus_crosscheck/results/crosscheck_summary.json`, `experiments/corpus_crosscheck/results/questions_10k_crosschecked.jsonl` | Computed relevance match |
| Ollama real run (proxy energy) | 20Q/40 calls; model `qwen2.5-coder:3b`; M3 8GB. always-small: acc 0.375, **3.803 E_proxy_j**, 0.457s. always-large: acc 0.375, **60.768 E_proxy_j**, 7.165s. heuristic-cascade: acc 0.375, **45.680 E_proxy_j**, 5.386s. jroute_proxy: same as always-large | `experiments/real_inference/ollama/real_inference_summary.json` | Real run, proxy metric |
| Big Pickle real run (proxy energy) | 500Q/1000 calls; model `opencode/big-pickle`; M3 8GB. always-small: acc 0.0178, **7.317 E_proxy_j**, 0.902s. always-large: acc 0.0051, **8.022 E_proxy_j**, 0.982s. heuristic-cascade: acc 0.0178, **14.357 E_proxy_j**, 1.763s (493/500 escalated). jroute_proxy: **same as always-large** (0 wins / 500 same / 0 losses) | `experiments/real_inference/bigpickle/real_inference_summary.json`, log | Real run, proxy metric (negative J-ROUTE result) |
| Physical energy/bytes (real hardware) | **Not measured yet** (no NVML/DCGM/RAPL/plug meter; no HBM/PCIe/NVLink bytes counters) | project limitation | Missing |

**Simple meaning:** we have proxy/simulation + real local logs, but **no proven physical energy-saving value** yet.

---

## 2) What others have reached (reported in literature; different setups, NOT our results)

Use only as reference/baseline context. Do not compare directly as same benchmark.

| Paper (local corpus) | Reported result (their setup) | Metric type | Use for comparison |
|---|---|---|---|
| GreenLLM (`2508.16449`) | Up to **~34% total energy reduction** reported; SLO-violation tradeoff noted (context shows small SLO-violation increase) | Real/experimental serving energy (paper-reported) | Energy reduction reference |
| AFlex (`2608.01891`) | Up to **~49% energy-per-token reduction** vs baselines reported; claims TTFT/TBT SLO satisfaction | Energy/token + SLO (paper-reported) | Scheduling/energy+SLO reference |
| Measured Joules, Learned Routes / CAMO-related energy-routing context (`2609.23085`) | About **~23% less mean answer energy** reported (example: 1692 J vs 2190 J in reported setup) | Measured joules/request (paper-reported) | Routing energy reference |
| FrugalGPT (`2305.05176`) | Up to **98% cost reduction** or better accuracy at same cost (reported) | Cost/quality (not physical energy) | Routing/cascade baseline context |
| RouteLLM (`2406.18665`) | Over **2x cost reduction** in some settings (reported) | Cost/quality (not physical energy) | Routing baseline context |

**Caution:** Different models, hardware, workloads, and metrics. Our current `E_proxy_j` is NOT comparable to paper-reported joules.

---

## 3) Our target values (what we should try to reach) — best setup

Set targets as **pass/fail gates** on the best setup (A100+DCGM+vLLM, real multi-model). Do not mark as achieved until measured.

| Metric | Minimum target (PASS) | Good target | Strong target | How to measure |
|---|---:|---:|---:|---|
| Energy per request vs always-large | **>=10% lower** mean J/request | >=20% lower | >=30% lower | DCGM/NVML energy (J), same workload |
| Quality/accuracy vs always-large | **No worse than -1%** (or equal) | Equal or better | Better | Task scorer on same test set |
| TTFT SLO compliance | **>=95%** requests within TTFT SLO | >=98% | >=99% | vLLM/request logs |
| TBT/TPOT SLO compliance | **>=95%** requests within TBT SLO | >=98% | >=99% | vLLM/request logs |
| p95 end-to-end latency vs always-large | **<=1.10x** always-large | <=1.0x | <1.0x | Request logs |
| Error/timeout rate | **<=2%** | <=1% | <0.5% | Run logs |
| J-ROUTE (real multi-model) | Beats always-large on energy with no quality loss | clear gain on 2+ workloads | stable across 3+ workloads | router logs + quality + energy |
| MDB-Sched (real serving) | Beats default/no-locality on TTFT or energy | beats on both | beats under load too | cold/warm/prefix/shared-load tests |
| Joint J-ROUTE+MDB-Sched | Better than best single baseline on energy with SLOs met | >=15% energy gain | >=25% energy gain | End-to-end benchmark |

### Practical "reached?" rule
- **Not reached:** no real measured joules/TTFT/TBT/KV evidence.
- **Partially reached:** measured on small setup but not stable/repeated/SLO-safe.
- **Reached:** passes minimum targets on repeated runs with logs.

---

## 4) Setup limits / stop thresholds (when to stop scaling)

Do not stop at 100/200. Scale up (double) until a real limit is hit. The "max value" to report is the last stable successful run before limit.

| Limit type | Stop threshold (when reached) | What to record |
|---|---|---|
| SLO limit | TTFT/TBT SLO compliance drops below **95%** | last stable concurrency/load |
| Reliability limit | Error/timeout rate > **2%** | failed config + error logs |
| GPU memory limit | OOM / cannot load model/batch | max model/batch/context |
| Thermal/power limit | Sustained throttling or unstable runs | temp/power trace + run ID |
| Runtime limit | Exceeds planned window (e.g., 2h/8h) | last completed sample size |
| Disk/log limit | Free disk < 10–20 GB (or log corruption risk) | disk state + archive action |
| Reproducibility limit | Same config not reproducible / logs corrupted | fix before scaling |

---

## 5) Best setup (for proper comparison)

- 1× NVIDIA A100 80GB (or H100), 32-core CPU, 128 GB RAM, 2 TB NVMe, Ubuntu 22.04
- NVIDIA driver + CUDA + DCGM/NVML
- vLLM serving (real TTFT/TPOT/KV metrics)
- 3 real models: small/medium/large (e.g., Qwen2.5 1.5B/7B/14B-Instruct)
- 3+ repeats, fixed seeds/configs, warmup excluded, confidence intervals

---

## 6) Evidence rule (must keep)

- No NVML/DCGM/RAPL/meter trace => **no "measured joules" claim**.
- No transfer counters => **no "real bytes moved reduced" claim**.
- One model + prompt modes => **no "real multi-model routing" claim**.
- Simulation/proxy only => label **proxy/simulation**.
- Negative result must be reported.

## Live target tracker (update every setup)
- MD: `paper/final/verification_report/TARGET_PROGRESS_TRACKER.md`
- PDF: `paper/final/verification_report/TARGET_PROGRESS_TRACKER.pdf`
- Update rule: after every setup/run, update current reached value; when target is crossed mark `CROSSED / REACHED` + `YES` with date and evidence path.
