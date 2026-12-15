# Implementation Log

Project: Energy-efficient LLM serving (Gap 1: J-ROUTE, Gap 2: MDB-Sched)  
Purpose: Track every implementation step (including small steps), status, files, and evidence.

## Status legend
- `planned` = not started
- `in_progress` = started
- `done` = completed
- `blocked` = cannot proceed yet

---

## Current implementation items

### IMPL-001 - Research folder and back-work documentation system
- Status: done
- Date: 2026-12-06
- Goal:
  - Create a permanent place on Device A to store all documents, implementation notes, and results.
- Files/folders:
  - `README.md`
  - `notes/definitions-and-assumptions.md`
  - `docs/notes/work-log.md`
  - `docs/notes/implementation-log.md`
  - `results/` (folder)
- Evidence:
  - Directory listing shows folders/files created.
- Notes:
  - This is the base record-keeping setup required before coding experiments.

### IMPL-002 - Tight definitions for all formulas/terms
- Status: done (v1)
- Date: 2026-12-06
- Goal:
  - Remove ambiguous math/measurement definitions before implementation.
- File:
  - `notes/definitions-and-assumptions.md`
- Key clarifications added:
  - Unit conventions and symbol meanings
  - Anti-double-counting rule for energy categories
  - `E_token` formula clarified (MACs vs FLOPs; avoid ambiguous `2*P_active`)
  - J-ROUTE and MDB-Sched terms fully defined
  - Measurement scope and required metadata
- Remaining open items:
  - Task acceptance function
  - TBT definition (avg vs p95)
  - "High-cost" memory levels for MDB-Sched
  - Static/idle power attribution rule
  - Remote tool-call energy accounting rule

### IMPL-003 - Laptop capability check for next 5 steps
- Status: done
- Date: 2026-12-06
- Goal:
  - Confirm what can/cannot be executed on this laptop.
- Result summary:
  - MacBook Air M3, 8 GB RAM, no NVIDIA/CUDA/NVML.
  - Can do: design, simulation, small prototype, local logging.
  - Cannot do (final proof): real NVIDIA GPU joules + HBM byte counter validation.
- Evidence:
  - Hardware commands recorded in work log (Entry 005).

### IMPL-004 - Step 1 math/formula PnC simulation (laptop-friendly)
- Status: done (proxy/math only)
- Date: 2026-12-06
- Goal:
  - Check formula/constraint math before real runs; change values across parameter sets (PnC/cartesian product) where real GPU run is not possible.
- Files:
  - `implementation/step1_math_simulation/run_math_simulation.py`
  - `implementation/step1_math_simulation/run_math_simulation_v2.py`
  - `implementation/step1_math_simulation/run_mdbsched_sensitivity.py`
  - `implementation/step1_math_simulation/run_mdbsched_sensitivity_v2.py`
  - `notes/step1-math-check-report.md`
  - `experiments/simulation/results/*`
- Result:
  - J-ROUTE: 176,256 total simulated combinations across v1+v2, 0 math/constraint violations, fallback behavior observed when no feasible action meets `t_tau`.
  - MDB-Sched: 795 proxy cases across grid+sensitivity, 0 violations, bytes/energy saved vs cold baseline in tested cases; divergence (min-bytes != min-energy) not observed but remains possible.
- Limits:
  - No hardware validation (no NVIDIA/NVML/HBM counters). Proxy only.

### IMPL-005 - Select coding/QA task and prefix-sharing trace
- Status: planned
- Goal:
  - Pick one small coding/QA task and one real/synthetic trace with repeated prefixes.
- Acceptance:
  - Dataset/trace source documented
  - Size, format, and license/source noted
  - Prefix reuse potential measured

### IMPL-006 - Measurement harness (prototype on this laptop)
- Status: planned
- Goal:
  - Log request, latency, tokens, correctness, and available power/energy proxies.
- Acceptance:
  - Script/module runs locally
  - CSV/JSON logs saved in `results/`
  - Metadata includes machine, model, sampling method

### IMPL-007 - J-ROUTE baseline (prototype)
- Status: planned
- Goal:
  - Implement route selection with `J_hat` and calibrated `p_cal >= t_tau`.
- Acceptance:
  - Baselines: always-small, always-large, heuristic cascade
  - Reports J/answer, J/correct, quality, violation rate

### IMPL-008 - MDB-Sched scoring prototype
- Status: planned
- Goal:
  - Implement `deltaB(r,g)` scoring and trace replay simulation.
- Acceptance:
  - Simulated bytes moved / reuse / latency metrics
  - Ablations: no-locality, KV-only, weight-only, unified

### IMPL-009 - A/B report (prototype)
- Status: planned
- Goal:
  - Produce a bytes-vs-joules style report (simulation/proxy on laptop; real hardware later).
- Acceptance:
  - Results saved in `results/`
  - Clear label: prototype vs hardware-validated


### IMPL-010 - Final docs/PDF regeneration with clean math notation (research paper + patent draft)
- Status: completed
- Goal:
  - Write formulas with best mathematical notation (unicode math symbols, no stray asterisk/slo typo chars).
  - Regenerate research paper and patent draft docs (md/docx/pdf) with clear format.
- Acceptance:
  - PDFs regenerate without markdown artifacts (bold/hr/lists/math ok).
  - Formulas use clean notation.
- Evidence:
  - `/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper.{md,docx,pdf}`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/patent/patent_draft.{md,docx,pdf}`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/scripts/paper_build/create_documents.py`

### IMPL-011 - LaTeX template for research paper (Paper 1 formatting basis)
- Status: created (compile pending; no LaTeX toolchain installed locally)
- Goal:
  - Reproduce Paper 1 formatting (two-column US Letter, Linux Libertine, title 20 pt, etc.) via a complete LaTeX template.
- Acceptance:
  - Template file created with title block, authors, abstract, two-column body, equations, figures, tables, references, page number.
- Evidence:
  - `/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper_latex.tpl.tex`

### IMPL-012 - ParkEase formatting enhancement (research paper + patent)
- Status: completed
- Goal:
  - Apply CP7 final project report formatting inspiration to research paper and patent draft.
  - Add document control tables, horizontal rule separators, improved section numbering.
  - Regenerate DOCX/PDF with consistent styling.
- Acceptance:
  - Research paper PDF: 7 pages with document control page, section separators, Big Pickle summary.
  - Patent draft PDF: 3 pages (1 control + 2 content), clean formatting.
  - Both use ParkEase CP7-inspired style (document control tables, `---` separators, consistent headers).
- Evidence:
  - `/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper.pdf` (7 pages)
  - `/Users/shwet/Device-A/research/energy-efficient-ai/patent/patent_draft.pdf` (3 pages)
  - `/Users/shwet/Device-A/research/energy-efficient-ai/docs/notes/work-log.md` (Entry 016)
