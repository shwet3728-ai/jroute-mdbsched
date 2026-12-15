# J-ROUTE + MDB-Sched: Energy-Efficient LLM Serving (Evidence-Backed Research Repo)

This repository contains the research artifacts for an **energy-efficient LLM serving** study that proposes and evaluates (in a bounded, auditable way) two decision formulations:

- **J-ROUTE** — a quality-constrained routing policy that selects a serving action by minimizing expected energy/cost **subject to a correctness/quality threshold**.
- **MDB-Sched** — a memory-distance-aware scheduler that minimizes expensive data movement (high-cost bytes moved) **subject to TTFT/TBT SLO constraints**.

The repo includes the paper (LaTeX/DOCX/PDF), simulation code/results, real local inference logs (proxy-metric runs), corpus cross-check artifacts, verification reports, and a practical scale-up/target-tracking package.

> **Evidence boundary (important):** This repo currently provides **simulation/proxy evidence** and **real local run logs with proxy energy**. It does **not** claim measured physical energy savings, real HBM/PCIe byte-movement reductions, or a deployed joint J-ROUTE+MDB-Sched production system.

---

## Project at a Glance

| Item | Status |
|---|---|
| J-ROUTE formulation | Defined (math/proxy formulation) |
| MDB-Sched formulation | Defined (math/proxy formulation) |
| Simulation evidence | Available (J-ROUTE + MDB-Sched) |
| Real local inference runs | Available (Ollama + BigPickle, proxy energy) |
| Physical energy measurement (NVML/DCGM/RAPL/meter) | Not measured |
| Real bytes-moved / KV transfer counters | Not measured |
| Real multi-model routing (separate models) | Not implemented/evaluated |
| Joint J-ROUTE + MDB-Sched runtime | Not implemented/evaluated |
| Verification/target tracker docs | Available (MD + PDF) |

---

## 1. Problem

LLM serving cost/energy is affected by two coupled decisions:

1. **Routing decision** (which model/path/action to use): cheaper actions may save energy but can reduce answer quality.
2. **Scheduling/memory-placement decision** (where KV/weights run, cache/locality behavior): poor locality can increase data movement, latency, and energy.

Most existing work covers parts of this space (routing/cascading, serving/KV systems, energy measurement), but this project focuses on a narrow, testable gap:

- a **quality-constrained energy-routing objective** (J-ROUTE), and
- a **memory-distance / high-cost-bytes objective under SLO constraints** (MDB-Sched),
- evaluated with explicit evidence labels (measured / observed / simulation / proxy / not validated).

---

## 2. Proposed Methods

### 2.1 J-ROUTE (Quality-Constrained Routing)

**Objective (formulation):**

Minimize expected total energy/cost of an action, subject to a minimum correctness/quality probability:

```text
a*(x) = argmin_{a in A(x)} E[J_total(x,a) | x]
s.t.   P(C(x,a)=1 | x) >= tau
```

Where:
- `x` = request/input
- `a` = serving action (small model, large model, cascade, etc.)
- `J_total` = total energy/cost term (decomposed in the paper)
- `C(x,a)=1` = action produces an acceptable/correct result
- `tau` = quality threshold

The paper also includes a cascade expected-cost/success decomposition and a practical estimator form (`p_cal`, fallback rule). In this repo, J-ROUTE is evaluated as a **formulation + simulation/proxy** (not a deployed calibrated multi-model router).

### 2.2 MDB-Sched (Memory-Distance-First Scheduling)

**Objective (formulation):**

Minimize expected high-cost bytes moved, subject to serving SLOs:

```text
min_{pi} E[BytesMoved_hi_cost(pi)]
s.t.    TTFT <= D_TTFT
        TBT  <= D_TBT
```

The project also uses a proxy placement score (`deltaB`) to prefer local/warm/prefix-reuse placements and penalize cold misses/spills. In this repo, MDB-Sched is evaluated as a **proxy simulation** (no real HBM/PCIe/NVLink byte counters).

### 2.3 Proxy Energy Metric (used in local runs)

Because physical power meters/counters were not available on the local M3 setup, real local runs use a proxy:

```text
E_proxy = P_idle * latency_s + k_in * n_in + k_out * n_out
```

Constants used in scripts:
- `P_idle = 8.0`
- `k_in = 0.005`
- `k_out = 0.02`

This is a **relative comparison proxy**, not measured physical joules.

---

## 3. What Was Actually Evaluated (Evidence)

### 3.1 Simulation / Proxy-Math Evidence

| Component | Result | Evidence |
|---|---|---|
| J-ROUTE v1 | 82,944 total combinations, 67,584 feasible, 15,360 fallback, **0 constraint/math violations** | `experiments/simulation/results/jroute_math_simulation_summary.json` |
| J-ROUTE v2 | 93,312 total combinations, 77,760 feasible, 15,552 fallback, **0 constraint/math violations** | `experiments/simulation/results/jroute_math_simulation_v2_summary.json` |
| MDB-Sched grid | 768 grid cases, 768 feasible, 0 violations/fallbacks; bytes saved vs cold 768/768; proxy energy saved vs cold 768/768; min-bytes==min-energy 768/768 | `experiments/simulation/results/mdbsched_math_simulation_summary.json` |
| MDB-Sched sensitivity v2 | 27 cases, **27/27 min-bytes == min-energy**, 0 divergence, 0 violations | `experiments/simulation/results/mdbsched_sensitivity_v2_summary.json` |

### 3.2 Real Local Inference Runs (Proxy Energy)

> “Small/large” in these runs are **prompt-mode proxies on one model** (not different model sizes). Energy is `E_proxy` (proxy), not hardware-measured joules.

| Run | Setup | Calls | Main observed result (proxy) | Evidence |
|---|---|---:|---|---|
| Ollama | `qwen2.5-coder:3b`, MacBook Air M3 8GB | 20Q / 40 calls | J-ROUTE proxy ended up same as always-large (`60.768 E_proxy_j`, 7.165s, acc 0.375 on known) | `experiments/real_inference/ollama/real_inference_summary.json` |
| BigPickle | `opencode/big-pickle`, MacBook Air M3 8GB | 500Q / 1000 calls | **Negative J-ROUTE result:** `jroute_proxy` same as `always_large` for all 500 rows (0 wins / 500 same / 0 losses). Heuristic cascade escalated 493/500 and was worse (`14.357 E_proxy_j`, 1.763s) vs always-large (`8.022 E_proxy_j`, 0.982s) | `experiments/real_inference/bigpickle/real_inference_summary.json` |

### 3.3 Corpus Cross-Check (Relevance Match, Not Correctness)

| Check | Result | Evidence |
|---|---|---|
| Question × corpus verification | 10,000 questions × 71 corpus rows = **710,000 pairs**; **276,726 matched (38.98%)** | `experiments/corpus_crosscheck/results/crosscheck_summary.json` |
| Full per-question×corpus MD (large) | Every question checked against every corpus row (YES/NO + reason) | `paper/final/verification_report/questions_10k_x_71_corpus_verification.md` |

**Meaning note:** this is a keyword/topic relevance match audit (and concept match for corpus-lookup families). It is **not** proof of answer correctness.

---

## 4. Key Findings (Honest Summary)

- The J-ROUTE and MDB-Sched formulations are mathematically/structurally consistent in the tested simulation/proxy sweeps (0 recorded violations).
- Real local logs exist and are auditable (Ollama + BigPickle).
- The BigPickle proxy routing result is **negative/no-gain** for J-ROUTE under the tested proxy setup (same as always-large). This is kept as an explicit result.
- The project currently has **no physical hardware proof** of energy/bytes reduction.
- The work is useful as a **bounded evidence-backed formulation + prototype audit package**, not as a claim of deployed/measured serving-energy improvement.

---

## 5. Repository Structure

```text
.
├── README.md
├── LICENSE
├── .gitignore
├── assets/
│   └── figures/                          # Generated summary figures
├── data/
│   ├── metadata/                         # Corpus manifests/indexes (papers/patents metadata)
│   └── literature/
│       ├── pdfs/                         # Collected paper PDFs (includes merged PDF)
│       ├── pdfs_invalid/                 # Invalid/failed PDF downloads
│       ├── extracted_text/               # Extracted paper texts
│       └── extracted_text_invalid/
├── docs/
│   ├── design/                           # Design/gap-filling docs
│   ├── notes/                            # Work log, assumptions, validation notes, download logs
│   └── reports/                          # Interim summaries
├── experiments/
│   ├── simulation/
│   │   ├── code/                         # J-ROUTE / MDB-Sched simulation scripts
│   │   └── results/                      # Simulation CSV/JSON outputs
│   ├── corpus_crosscheck/
│   │   └── results/                      # 10k question generation + 71-corpus cross-check outputs
│   └── real_inference/
│       ├── ollama/                       # Ollama local run logs/summary (proxy)
│       └── bigpickle/                    # BigPickle local run logs/summary (proxy)
├── paper/
│   ├── draft/                            # Earlier draft manuscript/sections
│   └── final/                            # Final manuscript package + verification reports
│       ├── manuscript/                   # Canonical LaTeX sections/figures/tables
│       ├── pdf/                          # Final paper PDFs
│       ├── editable/                     # Final DOCX
│       ├── quality_control/              # Audits
│       ├── reference_verification/        # Citation/reference checks
│       └── verification_report/           # Verification + scale-up + target tracker (MD/PDF)
├── patent/
│   └── draft/                            # Patent draft (md/docx/pdf)
└── scripts/
    ├── data_collection/                  # Corpus/paper metadata/download scripts
    ├── experiments/                      # Question gen, crosscheck, real-run scripts
    └── paper/                            # Paper figure/document helper scripts
```

---

## 6. Where to Start (Main Files)

### Paper deliverables
- Final paper PDF: `paper/final/pdf/Energy_Efficient_LLM_Serving.pdf`
- Final paper DOCX (editable): `paper/final/editable/Energy_Efficient_LLM_Serving.docx`
- Canonical LaTeX: `paper/final/manuscript/main.tex`
- LaTeX sections: `paper/final/manuscript/sections/`

### Verification / planning / tracking
- Verification report (PDF): `paper/final/verification_report/Verification_Report.pdf`
- Scale-up runbook (pre-flight + phases): `paper/final/verification_report/PRACTICAL_SCALEUP_EXECUTION_PLAN.md`
- Targets/baselines/thresholds (MD): `paper/final/verification_report/TARGETS_BASELINES_THRESHOLDS.md`
- Targets/baselines/thresholds (PDF): `paper/final/verification_report/TARGETS_BASELINES_THRESHOLDS.pdf`
- Live target tracker (MD): `paper/final/verification_report/TARGET_PROGRESS_TRACKER.md`
- Live target tracker (PDF): `paper/final/verification_report/TARGET_PROGRESS_TRACKER.pdf`
- Full 10k×71 verification matrix (large MD): `paper/final/verification_report/questions_10k_x_71_corpus_verification.md`

### Core evidence files
- J-ROUTE sims: `experiments/simulation/results/jroute_math_simulation_summary.json`, `experiments/simulation/results/jroute_math_simulation_v2_summary.json`
- MDB-Sched sims: `experiments/simulation/results/mdbsched_math_simulation_summary.json`, `experiments/simulation/results/mdbsched_sensitivity_v2_summary.json`
- Cross-check: `experiments/corpus_crosscheck/results/crosscheck_summary.json`
- Real runs: `experiments/real_inference/ollama/real_inference_summary.json`, `experiments/real_inference/bigpickle/real_inference_summary.json`

---

## 7. Reproduce / Run (Examples)

Run commands from the **repo root**.

### 7.1 Generate questions (10k)
```bash
python3 scripts/experiments/generate_10k_questions.py
```

### 7.2 Cross-check questions against corpus
```bash
python3 scripts/experiments/crosscheck_questions_corpus.py
```

### 7.3 Run local proxy inference (Ollama)
```bash
SAMPLE_N=20 SEED=42 OLLAMA_MODEL=qwen2.5-coder:3b python3 scripts/experiments/run_real_llm_sample.py
```

### 7.4 Run local proxy inference (BigPickle / OpenCode model)
```bash
SAMPLE_N=500 SEED=42 OPCODE_MODEL=opencode/big-pickle python3 scripts/experiments/run_real_llm_sample_bigpickle.py
```

### 7.5 Simulation scripts
Simulation code is in `experiments/simulation/code/` and outputs are in `experiments/simulation/results/`.

Examples:
```bash
python3 experiments/simulation/code/run_math_simulation.py
python3 experiments/simulation/code/run_math_simulation_v2.py
python3 experiments/simulation/code/run_mdbsched_sensitivity.py
python3 experiments/simulation/code/run_mdbsched_sensitivity_v2.py
```

> Note: Some scripts were reorganized for repo structure. If you run legacy scripts in isolation, verify paths first.

---

## 8. Practical Next Step (What is Needed for a “Perfect Practical”)

To move from proxy/simulation evidence to strong measured claims, the next setup should include:

- Real power/energy measurement (NVML/DCGM/RAPL/powermetrics/external meter), per-request joules, idle baseline
- Real multi-model routing (2-3 actual models), calibrated `p_cal`, real quality labels
- Real cascade verifier/escalation logs
- Real serving-stack scheduling metrics (TTFT/TBT/queue/KV hit/prefix hit/preemption/bytes movement evidence)
- End-to-end joint J-ROUTE + MDB-Sched evaluation against baselines
- Repeated runs, confidence intervals, and a reproducibility bundle

Use the runbook and tracker:
- `paper/final/verification_report/PRACTICAL_SCALEUP_EXECUTION_PLAN.md`
- `paper/final/verification_report/TARGET_PROGRESS_TRACKER.md`

---

## 9. Limitations (Current)

- No measured physical GPU/host energy (joules) for the local runs
- No measured HBM/PCIe/NVLink/KV-transfer byte counters
- Real local runs used one model with prompt-mode small/large proxies (not true multi-model routing)
- J-ROUTE proxy in BigPickle run showed no gain vs always-large (negative result)
- Cross-check is relevance matching, not correctness validation
- No deployed joint J-ROUTE+MDB-Sched serving runtime in this repo

---

## 10. License

This repository includes an Apache-2.0 `LICENSE` file.

If you plan to publish/reuse the paper content separately, a common split is:
- **Code/scripts:** Apache-2.0
- **Paper/docs/figures/text:** CC BY 4.0

(Use dual-licensing only if you add the corresponding license notices/files explicitly.)

---

## 11. Citation / Attribution Note

If you reference this project, please cite the manuscript in `paper/final/` and keep evidence labels intact (proxy/simulation/measured/not validated). Do not reinterpret proxy metrics as physical energy measurements.
