# Practical Scale-Up Execution Plan (Zero-Knowledge Runbook)

## 0) What this file is

This file is the **step-by-step practical execution plan** for this project:

- Project: `Energy-Efficient LLM Serving` (J-ROUTE + MDB-Sched)
- Location: `/Users/shwet/Device-A/research/energy-efficient-ai/`
- Purpose: explain what practical work is already done, what must be done on **large scale**, what the **setup/computer limit thresholds** are, and how a new person (with zero prior knowledge) can run everything in the correct order.
- Rule: **No fake data. No fake hardware metrics. No fake claims.** If something is proxy/simulated, label it proxy/simulated.

This is a runbook. It does **not** change the paper PDF/DOCX.

---

## 1) What practical things we have already done (evidence-backed)

These are already available in this repo (real artifacts/logs/scripts):

| Done item | What was done | Evidence (real files) | Status |
|---|---|---|---|
| Math/simulation evidence (J-ROUTE) | Cartesian-product simulation v1/v2 checked constraint/math violations | `experiments/simulation/results/jroute_math_simulation_summary.json`, `experiments/simulation/results/jroute_math_simulation_v2_summary.json`, `experiments/simulation/results/jroute_math_simulation.csv`, `experiments/simulation/results/jroute_math_simulation_v2.csv` | Done (proxy/simulation) |
| Math/simulation evidence (MDB-Sched) | Proxy grid simulation + sensitivity sweep | `experiments/simulation/results/mdbsched_math_simulation_summary.json`, `experiments/simulation/results/mdbsched_math_simulation.csv`, `experiments/simulation/results/mdbsched_sensitivity_v2.json`, `experiments/simulation/results/mdbsched_sensitivity_v2.csv` | Done (proxy/simulation) |
| Real local inference (Ollama) | 20 questions / 40 calls, model `qwen2.5-coder:3b`, M3 8GB | `experiments/real_inference/ollama/real_inference_summary.json`, `experiments/real_inference/ollama/real_inference_log.jsonl`, `scripts/experiments/run_real_llm_sample.py` | Done (real run, proxy energy) |
| Real local inference (Big Pickle) | 500 questions / 1,000 calls, model `opencode/big-pickle`, M3 8GB | `experiments/real_inference/bigpickle/real_inference_summary.json`, `experiments/real_inference/bigpickle/real_inference_log.jsonl`, `scripts/experiments/run_real_llm_sample_bigpickle.py` | Done (real run, proxy energy) |
| Negative-result evidence | Big Pickle J-ROUTE proxy selected same as `always_large` in all 500 rows; heuristic cascade escalated 493/500 and increased proxy energy/latency with no accuracy gain | `experiments/real_inference/bigpickle/real_inference_summary.json` | Done (important honest result) |
| Corpus cross-check | 10,000 questions × 71 corpus rows = 710,000 pairs; 276,726 matches (38.98%) as keyword/topic relevance matching (not correctness) | `experiments/corpus_crosscheck/results/crosscheck_summary.json`, `experiments/corpus_crosscheck/results/questions_10k_crosschecked.jsonl`, `experiments/corpus_crosscheck/results/questions_10k_crosscheck_matrix.csv`, `scripts/experiments/crosscheck_questions_corpus.py` | Done (relevance match, not correctness) |
| Full question×corpus verification MD | Every question checked against every corpus row | `paper/final/verification_report/questions_10k_x_71_corpus_verification.md` | Done |
| Reproducible scripts/manifests | Question generation, crosscheck, real-run, figure generation, evidence register | `scripts/`, `paper/final/diagrams_source/`, `paper/final/01_research_evidence_register.md` | Done |
| Clear boundaries | Proxy metrics labeled proxy; no physical joules/bytes claimed; no real multi-model routing / no deployed joint system claimed | Paper sections + `paper/final/verification_report/Verification_Report.pdf` | Done |

### What this means (simple)
- We have **real logs/artifacts** for simulations, corpus checks, and local model runs.
- We do **not** yet have real physical energy measurement (watts/joules from hardware counters), real multi-model routing, real KV/HBM bytes-moved counters, or a deployed joint J-ROUTE+MDB-Sched runtime.

---

## 2) What "large scale" means for this project (no arbitrary 100/200 cap)

Do **not** stop at 100 or 200 just because it looks like a round number.

Large scale means:
1. Increase workload size step-by-step.
2. Measure system limit at every step.
3. Stop only when a **real setup limit/stop condition** is hit.
4. Record the stop reason as evidence.

### Rule for scaling
- Start small (sanity run).
- Then increase by **doubling** (or x2/x1.5) until a stop condition is reached.
- The "threshold" is the **last successful run before the stop condition**.

Example (only example, not a fixed target): 20 -> 40 -> 80 -> 160 -> 320 -> 640 -> 1280 ... continue until setup limit.

---

## 3) Setup/computer limit thresholds (the real thresholds)

These are the thresholds to use. A run is "at limit" when any stop condition triggers.

### 3.1 Universal stop conditions (all machines)

| Metric / signal | How to check | Stop condition (threshold) | What to do |
|---|---|---|---|
| Run completion | Log/summary exists | Run crashes or does not finish | Reduce load by 50% and retry |
| Error/timeout rate | Count failed calls / total calls | > 2% failed/timeouts in a phase | Stop scaling up; record last stable size |
| Runtime budget | Wall-clock time | Exceeds planned window (e.g., 2 hr / 8 hr / overnight) | Stop; last completed size is threshold |
| Disk space | `df -h .` | Free space < 10 GB (or < 3x log growth estimate) | Stop and clean/archive logs |
| Output/log corruption | JSONL parse check | Any corrupted lines / missing fields | Fix script/checkpoint; rerun from checkpoint |
| Thermal throttling / overheating | OS metrics / fan/temperature tools | Sustained throttling, system warning, or unstable latency spikes from heat | Pause/cool down; reduce concurrency or size |
| Memory pressure | `vm_stat`, Activity Monitor / `top` / server monitor | Heavy swap, OOM, killed process, or system becomes unusable | Stop; reduce model size/batch/concurrency/sample |
| Reproducibility | rerun same config | Results cannot be reproduced (missing seed/config/logs) | Do not scale further until fixed |

### 3.2 This machine profile (known from project evidence)

| Item | Value (evidence) |
|---|---|
| Machine used in logs | Apple M3, 8 GB (stated in project summaries) |
| Real local runs already done | Ollama 20Q/40 calls; Big Pickle 500Q/1000 calls |
| Physical GPU energy counters (NVML/DCGM) | Not available on this setup |
| HBM/PCIe/NVLink byte counters | Not available on this setup |
| Practical limit type | Memory/thermal/runtime/model-availability limits |

### 3.3 Machine-specific thresholds (use what applies)

#### A) Apple Silicon laptop (M3 8GB class, like this project)
| Resource | Check command | Practical threshold / limit signal | Action |
|---|---|---|---|
| Unified memory | `sysctl -n hw.memsize` and Activity Monitor | Memory pressure yellow/red, swap grows fast, app killed | Use smaller model / smaller sample / close apps |
| CPU load | `top -l 1 | head -n 20` | Sustained overload + UI unusable | Reduce parallelism (use 1 worker) |
| Disk | `df -h .` | < 10 GB free | Stop and archive |
| Model availability | `ollama list` / `opencode --version` | Model missing or command fails | Install/select available model; record exact name |
| Long-run stability | run log count | Process interrupted repeatedly | Use checkpointed runs only; resume |
| Power/thermal (optional proxy) | `sudo powermetrics --samplers cpu_power,gpu_power -n 1` (macOS; needs sudo) | Cannot run sudo / no permission | Skip hardware power phase; mark as unavailable |

#### B) Linux + NVIDIA GPU server (for "perfect practical" energy/bytes)
| Resource | Check command | Practical threshold / limit signal | Action |
|---|---|---|---|
| GPU memory | `nvidia-smi` | OOM / near 100% VRAM with failures | Reduce batch/context/model size |
| GPU utilization/power logging | `nvidia-smi dmon -s pucvmet` | logger fails or missing | Fix driver/tools before experiment |
| GPU energy/telemetry | NVML/DCGM tools | counters unavailable | Record "not available" (do not fake) |
| System RAM | `free -h` | OOM / heavy swap | Reduce concurrency |
| Disk for traces | `df -h .` | < 20 GB for trace-heavy runs | Stop/expand storage |

### 3.4 Scaling threshold rule (how to pick "up to where setup has limit")

For each experiment type, keep a table:

| Run ID | Config | Size (questions/cases/requests) | Result | Time | Errors | Peak memory/VRAM | Stop condition hit? |
|---|---|---:|---|---:|---:|---|---|

The **maximum supported threshold** = last run with:
- completed successfully
- error rate <= 2%
- logs valid
- system stable

Do **not** claim a higher scale than this.

---

## 4) What to give for a more "perfect practical" (stronger, publishable-practical)

This is the target package to add beyond current proxy evidence.

| # | What to give | Why needed | Minimum acceptable evidence |
|---|---|---|---|
| 1 | Real power/energy measurement (must-have) | Current energy is proxy only | GPU/host power traces (NVML/DCGM/SMI/RAPL/powermetrics/external meter), per-request energy (J), idle baseline, mean/median/p95 + confidence intervals |
| 2 | Real multi-model routing experiment | Current "small/large" is prompt mode on one model | >=2-3 actual models (small/medium/large), real router decisions, real quality labels/scoring, calibrated `p_cal`, accuracy/quality vs energy/latency tradeoff |
| 3 | Real cascade implementation | Current cascade is heuristic/proxy | Actual verifier/accept rule, escalation logs, per-stage success/latency/energy, ablation (single vs cascade vs J-ROUTE) |
| 4 | Real scheduling/memory evidence | Current MDB-Sched is proxy simulation | Measured TTFT/TBT, KV-cache residency/hit/miss, bytes moved or transfer counters, queueing/load traces, cold/warm/prefix-hit comparisons on real serving stack |
| 5 | End-to-end joint system test | Current J-ROUTE and MDB-Sched not deployed together | J-ROUTE + MDB-Sched in one runtime with baselines (always-large, random, round-robin, no-locality scheduler) |
| 6 | Stronger experimental protocol | Needed for publishable claims | Repeated runs, fixed seeds/configs, hardware spec table, workload trace details, error bars, statistical tests, ablations/sensitivity tied to measured data |
| 7 | Artifact package | Needed for reproducibility | Exact commands, environment lock, raw logs/traces, plotting code, "reproduce table X/figure Y" README |

### What is needed (resources/tools) for the "perfect practical"

#### Hardware (choose based on available setup)
- Minimum (current style, proxy-only): laptop (M3 8GB ok), local model runtime.
- Better (real energy): machine with measurable power (NVIDIA GPU + NVML/DCGM, or Linux RAPL, or macOS `powermetrics` with sudo, or external watt meter).
- Best (serving/scheduling claims): GPU server + serving stack (vLLM/TGI/SGLang/etc.) exposing TTFT/TBT/KV/cache metrics.

#### Software/tools
- Python 3.10+ (or current working Python)
- `ollama` (for current local run path)
- `opencode` (for Big Pickle path used here)
- Git + shell
- Power tools (one of): `nvidia-smi`, DCGM, RAPL readers, `powermetrics` (macOS), external meter logger
- Serving stack (for scheduling/joint phases): vLLM or equivalent

#### Data/artifacts to preserve
- Raw JSONL logs (never overwrite blindly; checkpoint/resume)
- Summary JSON/CSV
- Config files (model names, seeds, sample sizes, thresholds)
- Hardware spec snapshot
- Exact commands run

---

## 5) Full module (phase-wise, one phase = one work)

**Rule:** Do one phase at a time. Do not start next phase until current phase output files exist and are checked.

### Pre-Flight (before Phase 0) — do this first

**Goal:** Make sure the person, machine, files, and rules are ready before touching any experiment.

**Who can do this:** anyone (zero knowledge). Do not run experiments until all pre-flight checks are marked PASS.

| Check | What to do | Command / action | PASS condition |
|---|---|---|---|
| PF-1 Project folder | Open the correct project folder | `cd /Users/shwet/Device-A/research/energy-efficient-ai && pwd` | Path prints exactly the project folder |
| PF-2 Read safety rules | Do not overwrite existing evidence; do not fake values | Read this file fully | You understand: no fake joules/bytes, no claim without logs |
| PF-3 Identify machine | Record machine/OS/CPU/RAM/disk | `uname -a`; `sw_vers || true`; `sysctl -n hw.memsize || true`; `df -h .` | Machine details saved |
| PF-4 Choose setup track | Decide which setup you have | **Track A (this laptop):** proxy/simulation/local runs only. **Track B (A100/Linux GPU server):** real energy/TTFT/KV measurements possible | Track selected and written in run log |
| PF-5 Tool access | Confirm required tools for selected track | Track A: `python3 --version`, `ollama --version`/`opencode --version`. Track B: also `nvidia-smi`, DCGM, vLLM | Required tools available (missing tools marked unavailable) |
| PF-6 Data/log safety | Create a new run folder (do not overwrite old results) | `mkdir -p results/step3_scaleup/runs/$(date +%Y%m%d_%H%M%S)` | New timestamped folder created |
| PF-7 Tracking sheet ready | Create a run log before first command | Create CSV/MD with columns: Date/time, Phase, Command, Model/setup, Sample size/grid size, Runtime, Success/Fail, Error %, Last stable threshold?, Output files, Notes | Tracking sheet exists |
| PF-8 Baseline reference | Confirm current baseline values are known | Open `paper/final/verification_report/TARGETS_BASELINES_THRESHOLDS.md` | You know current values and targets are NOT reached yet |
| PF-9 Stop rules understood | Know when to stop scaling | Read Section 3 (stop thresholds) | You know: stop on OOM/thermal/errors>2%/SLO<95%/disk low/runtime over limit |
| PF-10 Evidence rule understood | Know what cannot be claimed | If no power meter/NVML/RAPL trace => no “measured joules”. If no counters => no “real bytes moved”. If one model prompt-modes => no “real multi-model routing” | Rules acknowledged |

**Pre-Flight output (must exist before Phase 0):**
- machine details note
- selected track (A or B)
- run tracking sheet
- new timestamped run folder
- note: “targets not yet reached; current evidence is proxy/simulation unless measured”

---

### Phase 0 (One work): Preflight and setup-limit check
**Goal:** Confirm machine/tools/limits before any experiment.

Commands (copy-paste):
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
pwd
date
uname -a
sw_vers || true
sysctl -n machdep.cpu.brand_string || true
sysctl -n hw.memsize || true
sysctl -n hw.ncpu || true
df -h .
python3 --version
ollama --version || true
ollama list || true
opencode --version || true
```

Expected output:
- You can see machine specs, disk space, Python version, and whether `ollama`/`opencode` are installed.

Pass condition:
- Project path exists, Python works, at least one inference runtime works (ollama or opencode).

If fail:
- Install missing tool, or mark that phase unavailable.

Artifact to save (recommended):
```bash
mkdir -p results/step3_scaleup/preflight
# Save a preflight snapshot manually by redirecting command output to a file
```

---

### Phase 1 (One work): Environment lock (so results are reproducible)
**Goal:** Record exact environment and inputs.

Commands:
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
mkdir -p results/step3_scaleup/env
python3 --version > results/step3_scaleup/env/python_version.txt
ollama --version > results/step3_scaleup/env/ollama_version.txt 2>&1 || true
opencode --version > results/step3_scaleup/env/opencode_version.txt 2>&1 || true
ollama list > results/step3_scaleup/env/ollama_models.txt 2>&1 || true
git status > results/step3_scaleup/env/git_status.txt 2>&1 || true
ls -la scripts > results/step3_scaleup/env/scripts_list.txt
```

Pass condition:
- Files exist in `results/step3_scaleup/env/`.

---

### Phase 2 (One work): Validate existing baseline artifacts (no new claims)
**Goal:** Make sure existing evidence files are present and readable.

Commands:
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
python3 - <<'PY'
import json, csv, os
files=[
 'experiments/simulation/results/jroute_math_simulation_summary.json',
 'experiments/simulation/results/jroute_math_simulation_v2_summary.json',
 'experiments/simulation/results/mdbsched_math_simulation_summary.json',
 'experiments/simulation/results/mdbsched_sensitivity_v2.json',
 'experiments/corpus_crosscheck/results/crosscheck_summary.json',
 'experiments/real_inference/ollama/real_inference_summary.json',
 'experiments/real_inference/bigpickle/real_inference_summary.json',
]
for p in files:
    json.load(open(p))
    print('OK JSON', p)
for p in ['experiments/simulation/results/mdbsched_math_simulation.csv','experiments/simulation/results/mdbsched_sensitivity_v2.csv','experiments/corpus_crosscheck/results/questions_10k_crosscheck_matrix.csv']:
    with open(p) as f:
        r=csv.reader(f); header=next(r)
    print('OK CSV', p, 'cols=', len(header))
print('DONE')
PY
```

Pass condition:
- All files print `OK` and script ends with `DONE`.

---

### Phase 3 (One work): Small sanity real-inference run (smoke test)
**Goal:** Confirm the run script works before scaling.

Use a **small** sanity size only to check setup (this is a test, not the final scale).

Commands (Ollama path):
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
# Smoke test (small). Change SAMPLE_N only if needed.
SAMPLE_N=5 SEED=42 OLLAMA_MODEL=qwen2.5-coder:3b python3 scripts/experiments/run_real_llm_sample.py
```

Check output:
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
ls -lh experiments/real_inference/ollama/real_inference_summary.json experiments/real_inference/ollama/real_inference_log.jsonl
python3 - <<'PY'
import json
d=json.load(open('experiments/real_inference/ollama/real_inference_summary.json'))
print('model=', d.get('model'))
print('n=', d.get('n'))
print('total_real_calls=', d.get('total_real_calls'))
PY
```

Pass condition:
- Script finishes, summary/log files exist, JSON is readable.

If fail:
- Check `ollama list`, model name, and `ollama run <model> "hello"` manually.

---

### Phase 4 (One work): Large-scale real inference (up to setup limit, no arbitrary cap)
**Goal:** Scale real runs until the machine's safe limit (not 100/200 fixed).

**How to do it (important):**
- Keep one model/runtime fixed per experiment.
- Increase `SAMPLE_N` by doubling.
- Use checkpointed script (existing script appends/skips done QIDs).
- Stop at first limit condition (time/memory/thermal/errors/disk).

#### 4A. Ollama model path (local)
Start from last stable size and double:
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
# Example sequence (do NOT stop at 200; continue until limit)
# Run one size at a time, check logs after each run.
SAMPLE_N=20  SEED=42 OLLAMA_MODEL=qwen2.5-coder:3b python3 scripts/experiments/run_real_llm_sample.py
SAMPLE_N=40  SEED=42 OLLAMA_MODEL=qwen2.5-coder:3b python3 scripts/experiments/run_real_llm_sample.py
SAMPLE_N=80  SEED=42 OLLAMA_MODEL=qwen2.5-coder:3b python3 scripts/experiments/run_real_llm_sample.py
SAMPLE_N=160 SEED=42 OLLAMA_MODEL=qwen2.5-coder:3b python3 scripts/experiments/run_real_llm_sample.py
# ... keep doubling while stable
```

#### 4B. Big Pickle path (opencode)
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
# Example sequence (continue until limit)
SAMPLE_N=50   SEED=42 OPCODE_MODEL=opencode/big-pickle python3 scripts/experiments/run_real_llm_sample_bigpickle.py
SAMPLE_N=100  SEED=42 OPCODE_MODEL=opencode/big-pickle python3 scripts/experiments/run_real_llm_sample_bigpickle.py
SAMPLE_N=200  SEED=42 OPCODE_MODEL=opencode/big-pickle python3 scripts/experiments/run_real_llm_sample_bigpickle.py
SAMPLE_N=400  SEED=42 OPCODE_MODEL=opencode/big-pickle python3 scripts/experiments/run_real_llm_sample_bigpickle.py
SAMPLE_N=800  SEED=42 OPCODE_MODEL=opencode/big-pickle python3 scripts/experiments/run_real_llm_sample_bigpickle.py
# ... keep doubling while stable
```

After each run, check:
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
python3 - <<'PY'
import json
for p in ['experiments/real_inference/ollama/real_inference_summary.json','experiments/real_inference/bigpickle/real_inference_summary.json']:
    try:
        d=json.load(open(p))
        print(p)
        print('  model=',d.get('model'),' n=',d.get('n'),' calls=',d.get('total_real_calls'))
    except Exception as e:
        print('SKIP',p,e)
PY
df -h .
```

Stop when any limit condition hits (Section 3). Record:
- last successful `SAMPLE_N`
- failed `SAMPLE_N`
- reason (OOM/thermal/timeout/runtime/disk)

---

### Phase 5 (One work): Large-scale proxy/math simulations (up to compute limit)
**Goal:** Expand simulation coverage (still proxy/simulation) until compute/time limit.

Current evidence already includes v1/v2 J-ROUTE and MDB-Sched grid+sensitivity. For larger scale:
- increase parameter grid ranges/resolution in a **new script/version** (do not overwrite old results)
- save new JSON/CSV with versioned names

Commands (run existing baselines again only if needed):
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
ls -lh experiments/simulation/results/jroute_math_simulation_v2_summary.json experiments/simulation/results/mdbsched_math_simulation_summary.json experiments/simulation/results/mdbsched_sensitivity_v2_summary.json
```

Scale rule:
- Double grid size / parameter combinations per run.
- Stop when runtime too long, memory too high, or files too large for analysis.
- Threshold = largest completed grid/sensitivity run with valid CSV/JSON.

Required labels:
- `proxy simulation`
- `no physical energy measurement`

---

### Phase 6 (One work): Real power/energy measurement (must-have for perfect practical)
**Goal:** Replace proxy energy with measured energy where possible.

This phase depends on hardware. Do not fake.

#### Option A (macOS, this machine class) - limited proxy/power logging
```bash
# Requires sudo and may not be permitted in all environments
sudo powermetrics --samplers cpu_power,gpu_power,ane_power -n 10 --samplers cpu_power,gpu_power
```
If this works, log power during inference runs and store logs. Label clearly as **host power telemetry**, not per-GPU-joule NVML truth.

#### Option B (Linux NVIDIA GPU, preferred)
```bash
nvidia-smi
nvidia-smi --query-gpu=timestamp,name,utilization.gpu,utilization.memory,memory.used,power.draw,temperature.gpu --format=csv -l 1 > results/step3_scaleup/power/gpu_power_log.csv
```
Run the workload in another terminal, then stop logging.

Pass condition:
- Power log file exists and timestamps overlap with inference run timestamps.

If unavailable:
- Write `results/step3_scaleup/power/UNAVAILABLE.md` explaining exactly why (no NVIDIA, no sudo, no meter).

---

### Phase 7 (One work): Real multi-model routing experiment (not prompt-mode proxy)
**Goal:** Test real small/medium/large models.

Minimum:
- 2-3 actual models
- same questions
- real router choices
- real quality labels
- calibrated `p_cal` (or clearly documented calibration method)

Example setup commands (Ollama):
```bash
ollama list
# pull models only if machine can handle them (check memory first)
# ollama pull <small-model>
# ollama pull <medium-model>
# ollama pull <large-model>
```

Experiment design (must record):
- model names/sizes
- prompt template
- quality scoring method
- `tau` threshold
- calibration dataset split (train/calibrate/test)
- per-request decision log: chosen model, p_cal, feasible set, measured latency, measured/estimated energy, correctness

Pass condition:
- At least 2 real models run on same benchmark and logs show actual model switching.

No-go (do not claim as this phase):
- one model with "small/large prompt mode" only

---

### Phase 8 (One work): Real cascade implementation
**Goal:** Implement and test real verifier + escalation.

Required:
- stage order (small -> medium -> large or defined order)
- verifier/accept rule
- escalation condition
- per-stage logs (latency, energy, accepted/rejected, correctness)

Ablations:
- always-small
- always-large
- cascade-only
- J-ROUTE (with calibrated quality)

Pass condition:
- Logs show real stage-by-stage decisions and escalations (not simulated only).

---

### Phase 9 (One work): Real scheduling/memory experiment
**Goal:** Measure scheduling/memory effects on a real serving stack.

Need serving stack metrics (vLLM/TGI/SGLang or equivalent):
- TTFT
- TBT / TPOT
- queue delay
- KV cache hit/miss/residency (if exposed)
- preemption/recompute (if exposed)
- bytes moved / transfer counters (if hardware supports)

Test cases:
- cold start
- warm cache
- shared prefix hit
- memory pressure / eviction
- mixed batch load

Pass condition:
- Measured TTFT/TBT and at least one memory-locality metric collected from real runtime.

---

### Phase 10 (One work): End-to-end joint system test (J-ROUTE + MDB-Sched)
**Goal:** Run routing + scheduling together in one runtime.

Baselines:
- always-large
- random routing
- round-robin / default scheduler
- no-locality scheduler

Treatment:
- J-ROUTE only
- MDB-Sched only
- J-ROUTE + MDB-Sched (joint)

Metrics:
- quality/accuracy
- latency (p50/p95)
- TTFT/TBT
- energy (measured if possible)
- bytes moved (measured if possible)

Pass condition:
- one joint run completed with logs and baseline comparison table.

---

### Phase 11 (One work): Final packaging (evidence bundle)
**Goal:** Make results auditable for another person.

Create:
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
mkdir -p results/step3_scaleup/final_bundle
```

Bundle must include:
- `commands_run.txt` (exact commands)
- `hardware_spec.txt`
- `env/` snapshots
- raw logs (`*.jsonl`)
- summaries (`*.json`, `*.csv`)
- plots and plot script
- `README_reproduce.md` with "reproduce table/figure" mapping
- `KNOWN_LIMITATIONS.md` (what was not measured)

Pass condition:
- A new person can open README and rerun from Phase 0.

---

## 6) Commands cheat-sheet (quick copy-paste)

### Go to project
```bash
cd /Users/shwet/Device-A/research/energy-efficient-ai
```

### Check machine
```bash
uname -a
sw_vers || true
sysctl -n hw.memsize || true
sysctl -n hw.ncpu || true
df -h .
```

### Check tools/models
```bash
python3 --version
ollama --version || true
ollama list || true
opencode --version || true
```

### Run existing real-inference scripts
```bash
# Ollama sample (proxy energy)
SAMPLE_N=20 SEED=42 OLLAMA_MODEL=qwen2.5-coder:3b python3 scripts/experiments/run_real_llm_sample.py

# Big Pickle sample (proxy energy)
SAMPLE_N=500 SEED=42 OPCODE_MODEL=opencode/big-pickle python3 scripts/experiments/run_real_llm_sample_bigpickle.py
```

### Quick result check
```bash
python3 - <<'PY'
import json
for p in [
 'experiments/real_inference/ollama/real_inference_summary.json',
 'experiments/real_inference/bigpickle/real_inference_summary.json'
]:
    d=json.load(open(p))
    print(p)
    print('  model=',d.get('model'),' n=',d.get('n'),' calls=',d.get('total_real_calls'))
PY
```

---

## 7) What the person must write down during every phase (mandatory log)

For every run, record a row in a tracking sheet (CSV/MD):

| Date/time | Phase | Command | Model/setup | Sample size / grid size | Runtime | Success/Fail | Error % | Last stable threshold? | Output files | Notes (thermal/OOM/etc.) |
|---|---|---|---|---:|---:|---|---:|---|---|---|

No row = run not trusted.

---

## 8) Simple rules to avoid wrong claims

- If no power meter/NVML/RAPL/powermetrics trace: **do not** say "measured joules".
- If no transfer counters: **do not** say "real bytes moved reduced".
- If one model with two prompts: **do not** say "real multi-model routing".
- If simulation only: label **simulation/proxy**.
- If result is negative (no gain): report it (this is good scientific practice).
- Always give file paths for evidence.

---

## 9) Current project status vs perfect practical (gap view)

| Area | Current status | Perfect practical target |
|---|---|---|
| J-ROUTE | Proxy/sim + prompt-mode local proxy run | Real multi-model routing with calibrated `p_cal` |
| MDB-Sched | Proxy simulation + sensitivity | Real TTFT/TBT/KV/bytes-moved measurements |
| Energy | `E_proxy` only | Measured per-request joules (power traces) |
| Cascade | Heuristic/proxy | Real verifier + escalation logs |
| Joint system | Not deployed | End-to-end J-ROUTE+MDB-Sched runtime |
| Scale | 20Q/40 calls and 500Q/1000 calls + 710k relevance checks | Scale until setup limit + repeated measured trials |

---

## 10) One-line instruction for a new person (zero knowledge)

"Start at Phase 0, run one phase at a time, save logs after every run, never skip stop-condition checks, and never claim measured energy/bytes unless the measurement tool actually recorded them."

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

## Live target tracker (update every setup)
- MD: `paper/final/verification_report/TARGET_PROGRESS_TRACKER.md`
- PDF: `paper/final/verification_report/TARGET_PROGRESS_TRACKER.pdf`
- Update rule: after every setup/run, update current reached value; when target is crossed mark `CROSSED / REACHED` + `YES` with date and evidence path.
