# J-ROUTE + MDB-Sched (Energy-Efficient LLM Serving)

Evidence-backed research repo for **energy-efficient LLM serving** with two proposed directions:

- **J-ROUTE**: quality-constrained routing (energy/cost objective under `P(correct) >= tau`)
- **MDB-Sched**: memory-distance/bytes-moved-aware scheduling under TTFT/TBT SLO constraints

This repo contains the manuscript, simulations, real local proxy-run logs, corpus cross-check artifacts, and verification/target-tracking docs.  
**Important:** current energy/bytes results are mostly **proxy/simulation** unless explicitly measured with hardware counters.

## Repository structure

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
│       ├── pdfs/                         # Collected paper PDFs (and merged PDF)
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
│       └── verification_report/           # Verification + scale-up + target tracker (MD/PDF)
├── patent/
│   └── draft/                            # Patent draft (md/docx/pdf)
└── scripts/
    ├── data_collection/                  # Corpus/paper metadata/download scripts
    ├── experiments/                      # Question gen, crosscheck, real-run scripts
    └── paper/                            # Paper figure/document helper scripts
```

## Key evidence (current)

- J-ROUTE simulations: v1 82,944 combos, v2 93,312 combos, **0 constraint/math violations** (proxy/simulation)
- MDB-Sched simulations: 768 grid + 27 sensitivity cases, **0 violations** (proxy/simulation)
- Real local inference (proxy energy, not measured joules):
  - Ollama `qwen2.5-coder:3b` (M3 8GB): 20 questions / 40 calls
  - BigPickle `opencode/big-pickle` (M3 8GB): 500 questions / 1,000 calls
- BigPickle negative routing result: `jroute_proxy` same as `always_large` (0 wins / 500 same / 0 losses); heuristic cascade worse
- Corpus cross-check: 10,000 questions × 71 corpus rows = 710,000 pairs, 276,726 matches (38.98%, **relevance match, not correctness**)

## Main files to open

- Final paper PDF: `paper/final/pdf/Energy_Efficient_LLM_Serving.pdf`
- Final paper DOCX: `paper/final/editable/Energy_Efficient_LLM_Serving.docx`
- Final LaTeX: `paper/final/manuscript/main.tex`
- Verification report: `paper/final/verification_report/Verification_Report.pdf`
- Scale-up runbook (pre-flight + phases): `paper/final/verification_report/PRACTICAL_SCALEUP_EXECUTION_PLAN.md`
- Targets/baselines/thresholds: `paper/final/verification_report/TARGETS_BASELINES_THRESHOLDS.md`
- Live target tracker (update every setup): `paper/final/verification_report/TARGET_PROGRESS_TRACKER.md`
- Full 10k×71 verification matrix (large): `paper/final/verification_report/questions_10k_x_71_corpus_verification.md`

## Reproduce / rerun (examples)

Run from repo root:

```bash
# generate 10k questions
python3 scripts/experiments/generate_10k_questions.py

# cross-check questions against corpus index
python3 scripts/experiments/crosscheck_questions_corpus.py

# real local proxy run (Ollama)
SAMPLE_N=20 SEED=42 OLLAMA_MODEL=qwen2.5-coder:3b python3 scripts/experiments/run_real_llm_sample.py

# real local proxy run (BigPickle / OpenCode model)
SAMPLE_N=500 SEED=42 OPCODE_MODEL=opencode/big-pickle python3 scripts/experiments/run_real_llm_sample_bigpickle.py
```

Simulation code/results are in `experiments/simulation/code/` and `experiments/simulation/results/`.

## Evidence / claim boundaries

- No measured physical joules (no NVML/DCGM/RAPL/power-meter trace in current local runs)
- No real HBM/PCIe/NVLink bytes-moved counters
- “Small/large” in local real runs were prompt-mode proxies (not separate model sizes)
- Cross-check is relevance matching, not answer correctness
- Negative results are kept and reported

## License

- Repository currently includes `LICENSE` (Apache-2.0).
- If you publish paper/figures separately, consider dual licensing: code `Apache-2.0`, paper/docs/figures `CC BY 4.0` (add a note/file if you choose that).
