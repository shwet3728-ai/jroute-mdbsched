# Required Setup, Tools, and Missing Experiments (Future Record)

**Project:** Energy-Efficient LLM Serving (J-ROUTE + MDB-Sched)  
**Date recorded:** 2026-12-17  
**Purpose:** Record what experiments were **not performed** due to lack of tools/resources, and what is needed to run them properly in the future.  
**Rule:** Do not claim “reached/validated” for any item below until real measured evidence exists (logs/counters/meters).

---

## 1) Experiments NOT performed (because of missing tools/resources)

### 1.1 Physical energy measurement (real joules/watts)
- **Not performed:** Per-request real energy measurement for routing/scheduling (J/request, power trace, idle baseline subtraction, total GPU/host energy).
- **What we did instead:** Proxy energy `E_proxy = P_idle*latency_s + k_in*n_in + k_out*n_out` (P_idle=8.0, k_in=0.005, k_out=0.02) in local runs.
- **Why not performed:** No power-measurement tools/hardware on local test setup.
- **Missing:** NVML/DCGM (GPU), RAPL/powermetrics (host) or external power meter; GPU server (recommended A100/H100 Linux).

### 1.2 Real memory/data-movement measurement (MDB-Sched proof)
- **Not performed:** Actual bytes moved over HBM/PCIe/NVLink, KV-cache transfer volume, cold/warm/prefix-hit movement in a real serving stack.
- **What we did instead:** MDB-Sched simulation/proxy (bytes/energy proxy formulas; 768 grid + sensitivity).
- **Why not performed:** No hardware counters/profilers and no instrumented serving environment.
- **Missing:** DCGM/Nsight/profiler counters, vLLM (or similar) KV/cache telemetry, instrumentation for KV locality/prefix hit/miss/spill/eviction bytes. *Only claim “bytes moved” if counter actually measures it.*

### 1.3 Real multi-model J-ROUTE experiment
- **Not performed:** Routing across **separate real models** (small/medium/large) with measured quality + measured energy.
- **What we did instead:** Prompt-mode “small/large” proxy on one model (Ollama / BigPickle) with proxy energy.
- **Why not performed:** No multi-model serving setup and no calibrated routing pipeline.
- **Missing:** 2–3 deployed models on same platform, model-loading/runtime setup, labeled evaluation/scoring pipeline, calibrated `p_cal` (confidence).

### 1.4 Real cascade/verifier experiment (true J-ROUTE cascade)
- **Not performed:** Small-model answer -> verifier/confidence (`p_cal`) -> escalate-to-large only when needed, with real quality/energy tradeoff.
- **What we did instead:** Heuristic cascade in BigPickle proxy run (negative/worse: 493/500 escalations, higher proxy energy/latency).
- **Why not performed:** No verifier/confidence calibration and no reliable correctness labels/scoring for this setup.
- **Missing:** Verifier model/rule, calibrated confidence scores, gold labels or reliable scoring for correctness.

### 1.5 Real serving-stack MDB-Sched experiment
- **Not performed:** Scheduler A/B test in a real LLM server (default/no-locality vs MDB-Sched policy) measuring TTFT/TBT/energy/bytes.
- **What we did instead:** Proxy/mathematical simulation (0 violations; min-bytes==min-energy in tested proxy cases).
- **Why not performed:** No real serving stack with scheduler/KV instrumentation.
- **Missing:** vLLM/TGI-like serving stack, request queue + KV/prefix cache controls, TTFT/TBT logging, placement/scheduling hooks.

### 1.6 Joint end-to-end experiment (J-ROUTE + MDB-Sched together)
- **Not performed:** Combined system test where routing and memory-aware scheduling run together.
- **Why not performed:** Neither real routing stack nor real MDB-Sched runtime was built/instrumented.
- **Missing:** Integrated runtime, common workload/log schema, baseline comparisons (always-large + default scheduler).

### 1.7 SLO/latency/error validation at real serving scale
- **Not performed:** Measured TTFT/TBT SLO compliance, p95 latency vs always-large, error/timeout rate under increasing load until setup limit.
- **What we did instead:** Small local runs (Ollama 20Q/40 calls; BigPickle 500Q/1000 calls) with proxy latency/energy.
- **Why not performed:** No load harness/concurrency test setup and no production-like serving environment.
- **Missing:** Load generator/concurrency harness, sustained-run monitoring, GPU server capacity, stable serving deployment.

### 1.8 Statistical/reproducibility validation
- **Not performed:** Repeated runs (seeds), confidence intervals, significance tests, reproducibility bundle on real measured setup.
- **Why not performed:** Real measurement setup not available; current evidence is limited/proxy.
- **Missing:** Controlled hardware environment, repeated experiment automation, result aggregation (CI/p-values), raw logs + config snapshots.

---

## 2) Things needed to do this (future setup checklist)

### 2.1 Hardware / environment (best practical)
- **GPU server:** 1x NVIDIA **A100 80GB** (or H100), Ubuntu 22.04 Linux.
- **Resources:** enough CPU/RAM, **>=200 GB free disk** for models/logs, stable cooling/power (no throttling).
- **Access:** SSH/sudo to install drivers/tools; ability to run long jobs.
- (Optional) External wall power meter for sanity-check.

### 2.2 Measurement tools (for real evidence)
- **GPU power/energy:** NVIDIA driver + `nvidia-smi`, **NVML/pynvml** or **DCGM** logging (power, util, mem, temp) with timestamps.
- **Energy calc:** script to integrate power over request/runtime (`J = ∫W dt`) + idle baseline.
- **Serving latency metrics:** TTFT, TBT/TPOT, end-to-end latency, p95, queue delay.
- **Memory/KV evidence (MDB-Sched):** vLLM/cache metrics (prefix/KV hit-miss, evictions/preemptions, cache usage) + profiler counters where available (Nsight/DCGM).
- **System logs:** errors/timeouts/OOM/thermal throttling/disk usage.

### 2.3 Software stack
- Python 3.10+ (venv), `vllm` (or equivalent serving stack), PyTorch/CUDA-compatible setup.
- Packages for logging/analysis: `pynvml`/DCGM client, `pandas`, `numpy`, `matplotlib` (and async HTTP/load client).
- Load runner (concurrency/rate control, fixed seeds, request trace replay).

### 2.4 Models (real multi-model J-ROUTE)
- **2–3 real models** on same platform (small/medium/large) + one **always-large baseline**.
- Same serving interface/wrapper for all models.
- Enough GPU memory/model config to load/run them reliably.

### 2.5 Workload + quality labels
- Evaluation dataset/prompts (task-appropriate) with **gold answers or scoring rubric**.
- Scorer (exact/regex/rubric/judge) documented in advance.
- Enough samples per run + repeated runs (seeds) for confidence intervals.

### 2.6 J-ROUTE components to implement
- Request feature/confidence estimator (`p_cal`) and calibration data.
- Router policy: minimize expected energy/cost subject to `P(correct) >= tau`.
- Cascade path: small -> verify/confidence -> escalate to large (log every decision).
- Per-request logs: model/action, `p_cal`, escalated, correct/score, TTFT/TBT/latency, energy_j.

### 2.7 MDB-Sched components to implement
- Baseline scheduler config (default/no-locality) vs MDB-Sched policy.
- Prefix/KV-locality-aware placement/batching controls (or policy layer over vLLM).
- A/B runs on same workload; log TTFT/TBT, p95, KV/prefix hits, evictions, memory pressure, energy.

### 2.8 Joint experiment setup
- One common workload + same configs for fair comparison.
- Baselines: **always-large+default**, J-ROUTE only, MDB-Sched only, **J-ROUTE+MDB-Sched**.
- Concurrency/load sweep (double load until limit; do not cap at 100/200).

### 2.9 Experiment process (must-have for valid “reached” claims)
- Pre-flight checklist (machine specs, tool check, timestamped run folder, tracking sheet).
- Fixed configs/seeds, repeated runs (>=3), raw logs (JSONL/CSV) + summaries.
- Stop/limit rules: stop on SLO <95%, error/timeout >2%, OOM, thermal throttling, runtime/disk limit; report last stable run.
- Update tracker after each run: `paper/final/verification_report/TARGET_PROGRESS_TRACKER.md` (mark “CROSSED/REACHED” only with measured evidence).

---

## 3) Minimum viable setup (to start first real measurement)

- A100 Linux + vLLM + **2 models** (small/large) + **DCGM/NVML power logging** + 100–500 labeled prompts + load script.
- Run 4 baselines on same workload:
  1. always-large + default scheduler
  2. J-ROUTE (real models) + default scheduler
  3. always-large + MDB-Sched/locality-aware
  4. J-ROUTE + MDB-Sched
- Log per request: prompt ID, model/action, escalated, correctness, TTFT, TBT/TPOT, end-to-end latency, p95, errors, energy_j (measured), power trace reference.

---

## 4) Evidence rules (no fake claims)

- No NVML/DCGM/RAPL/meter trace => **no “measured joules”** claim.
- No real bytes counters/telemetry => **no “real bytes moved”** claim.
- Prompt-mode small/large on one model => **no “real multi-model routing”** claim.
- Cross-check relevance match => **not correctness**.
- Mark targets as **CROSSED/REACHED** only when measured and logged.

---

## 5) Related files (use with this doc)

- Targets/baselines/thresholds: `paper/final/verification_report/TARGETS_BASELINES_THRESHOLDS.md`
- Scale-up runbook (pre-flight + phases): `paper/final/verification_report/PRACTICAL_SCALEUP_EXECUTION_PLAN.md`
- Live target tracker (update every setup): `paper/final/verification_report/TARGET_PROGRESS_TRACKER.md`
- Verification report: `paper/final/verification_report/Verification_Report.pdf`
- Final manuscript: `paper/final/pdf/Energy_Efficient_LLM_Serving.pdf`
