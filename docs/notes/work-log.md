# Work Log (Back-Work Record)

Project: Energy-efficient LLM serving (Gap 1: J-ROUTE, Gap 2: MDB-Sched)  
Location: `/Users/shwet/Device-A/research/energy-efficient-ai/`  
Rule: Record every meaningful step, including small fixes.

## 2026-12-06

### Entry 001 - Initial research/design draft created
- Time (local): around 01:40-01:42
- Action:
  - Created folder on Device A: `/Users/shwet/Device-A/research/energy-efficient-ai/`
  - Created initial markdown design document: `gap-filling-energy-efficient-llm-serving.md`
- Purpose:
  - Capture known base, gaps, proposed formulas, and plan.
- Result:
  - Draft v0.1 markdown created.
- Evidence:
  - File exists: `gap-filling-energy-efficient-llm-serving.md`

### Entry 002 - First PDF generated
- Time (local): around 01:58
- Action:
  - Generated PDF from structured content: `gap-filling-energy-efficient-llm-serving.pdf`
- Purpose:
  - Provide a shareable document format.
- Result:
  - PDF created.
- Issue found:
  - User feedback: format not good; formulas/symbols not clearly explained.

### Entry 003 - PDF rewritten with formula explanations
- Time (local): around 01:58-02:00
- Action:
  - Rebuilt PDF with clean numbered sections, tables, and detailed term explanations.
  - Added explicit explanation for `E_min >= k_B * T * ln(2)`.
- Purpose:
  - Make every formula understandable (what term means, why used, contribution).
- Result:
  - PDF updated (single-column, clearer format).
- Evidence:
  - `gap-filling-energy-efficient-llm-serving.pdf` regenerated.

### Entry 004 - Reference paper inspected (format inspiration)
- Time (local): around 02:00-02:02
- Action:
  - Inspected `/Users/shwet/Downloads/reserch0001.pdf` using `pdfinfo` and text extraction (`pdftotext -layout`).
  - Checked section/figure/table structure (example: Figure 1-5, Table 1-3, numbered sections).
- Constraint:
  - PDF/image content could not be viewed visually by model; text/layout extraction used.
- Purpose:
  - Match a good academic structure while keeping single-column layout as requested.
- Result:
  - Structure lessons applied to our PDF (numbered tables, figure caption, references section).

### Entry 005 - Laptop capability and formula validity check
- Time (local): around 02:02-02:03
- Action:
  - Checked local machine specs:
    - MacBook Air, Apple M3, 8-core CPU, 10-core GPU, 8 GB RAM, macOS 27.2.1 (arm64)
  - Checked dimensional/mathematical validity of main formulas.
- Findings:
  - Laptop is suitable for prototype/simulation and small local tests.
  - Laptop is not suitable for final NVIDIA/Datacenter GPU energy-counter + HBM-byte validation (no CUDA/NVML).
  - Main formulas are dimensionally consistent and mathematically usable as engineering models.
  - Some terms need tighter definitions (FLOPs vs MACs, memory category boundaries, per-request quality guarantee interpretation, bytes-scope consistency).
- Result:
  - Validation summary delivered in chat.
- Next action:
  - Create formal definitions/assumptions document and implementation log structure.

### Entry 006 - Documentation system for back-work created
- Time (local): around 02:03+
- Action:
  - Created folders: `notes/`, `implementation/`, `results/`
  - Created `README.md`
  - Created `notes/definitions-and-assumptions.md`
  - Created `docs/notes/implementation-log.md`
  - Created this work log
- Purpose:
  - Ensure every small step and all back work is documented and recoverable.
- Result:
  - Documentation system in place.
- Evidence:
  - Files/folders exist under `/Users/shwet/Device-A/research/energy-efficient-ai/`


### Entry 007 - Reference paper outline/data extraction documented
- Time (local): around 02:10+
- Action:
  - Extracted outline/data from /Users/shwet/Downloads/reserch0001.pdf (pdfinfo, pdftotext layout, pypdf text extraction).
  - Created full reference outline doc: notes/reference-reserch0001-outline.md
  - Created PDF version: notes/reference-reserch0001-outline.pdf
- Covered:
  - Section-by-section outline (1-8 + appendices A-F)
  - Figures 1-5 (captions, what shown, data/variables)
  - Tables 1-5, Appendix A weighted performance table, Appendix B full model profiling table, Appendix D selection tables
  - Algorithm 1 (Model Selector) and Algorithm 2 (Cost Budget Tracker)
  - Datasets, metrics, setup, key numbers, limitations
- Constraint:
  - PDF/images could not be viewed visually by model; text/caption extraction used.
- Evidence:
  - notes/reference-reserch0001-outline.md
  - notes/reference-reserch0001-outline.pdf

### Entry 008 - Step 1 math simulation (PnC/value sweeps) executed
- Time (local): around 02:17-02:20
- Action:
  - Created step folders: `implementation/step1_math_simulation..step4_*`, `results/step1..step4`, `notes/templates/`.
  - Saved reusable future-work template: `notes/templates/step-record-template.md`.
  - Implemented and ran laptop-friendly math/proxy simulations (no GPU):
    - `implementation/step1_math_simulation/run_math_simulation.py` (v1)
    - `run_math_simulation_v2.py` (J-ROUTE clearer cascade semantics + broader regime)
    - `run_mdbsched_sensitivity.py` and `run_mdbsched_sensitivity_v2.py`
  - Generated CSV+JSON outputs in `experiments/simulation/results/`.
  - Wrote report: `notes/step1-math-check-report.md` and `implementation/step1_math_simulation/README.md`.
- Method:
  - Cartesian-product parameter sweeps over all selected value sets.
  - Cascade order PnC: all permutations of 2 and 3 models from [small,medium,large].
  - Checked constraint/feasibility violations and energy/quality tradeoff behavior.
- Results (summary):
  - J-ROUTE v1: 82,944 combos, 67,584 feasible, 15,360 fallback, 0 violations.
  - J-ROUTE v2: 93,312 combos, 77,760 feasible, 15,552 fallback, 0 violations.
  - MDB-Sched v1: 768 cases, 768 feasible, 0 violations, bytes+proxy-energy saved vs cold baseline in all cases.
  - MDB-Sched sensitivity v2: 27 cases, 0 violations, min-bytes==min-energy in tested set (divergence not observed; still a real-world risk to validate).
- Limits:
  - Proxy/math simulation only; no real NVML/DCGM/HBM-byte measurements.
  - Cascade advantage not shown by simplified model; needs real calibrated `p_cal` and measured `J_i`.
- Evidence:
  - `experiments/simulation/results/*.json`, `experiments/simulation/results/*.csv`, `notes/step1-math-check-report.md`

### Entry 009 - Download/patent request handled (partial, validated)
- Time (local): around 02:23-02:40
- Action:
  - Created papers/patents/extracted/metadata/scripts folders.
  - Downloaded arXiv paper PDFs and extracted text (52 kept + 2 invalid moved).
  - Built validated manifest with SHA256/bytes/pages/text chars/relevance score.
  - Saved 19 patent candidate records with source URLs (no patent PDFs downloaded).
  - Generated simple PDF report: notes/downloads/papers-patents-library-report.pdf
- Validation:
  - Relevance formula R(d)=3*T_core+2*T_support+1*A_terms-3*N_terms; include if R>=4 and has LLM+energy terms.
  - File checks: PDF magic, SHA256, extracted text.
- Limits:
  - Did not reach 100+100 (200 PDFs). arXiv rate limits (429) and patent PDF access/bulk constraints.
  - No random files added; partial results logged honestly.
- Evidence:
  - metadata/papers_download_manifest.csv/.json
  - data/metadata/patents_top100_seed.json
  - notes/downloads/papers-patents-library-report.pdf

### Entry 010 - Real inference sample started
- Time (local): around 11:42+
- Action: started local real-LLM sample run (SAMPLE_N=20) using ollama qwen2.5-coder:3b via scripts/experiments/run_real_llm_sample.py.
- Note: only one local model available; small/large are prompt-mode proxies. Energy is proxy, not hardware joules. Full 10k x directions real run is not realistic on this laptop.
- Evidence: notes/real-inference-run-status.md, experiments/real_inference/ollama/

### Entry 011 - Real inference sample completed
- Time (local): around 11:43
- Action: completed SAMPLE_N=20 real local inference run (40 Ollama calls, qwen2.5-coder:3b).
- Result: 20 questions logged with 4 routing directions + 4 scheduling proxy directions per question.
- Metrics (proxy-energy): always_small avg 3.80J/0.46s, always_large avg 60.77J/7.17s, heuristic_cascade avg 45.68J/5.39s, jroute_proxy avg 60.77J/7.17s; accuracy_on_known 0.375 for all (small sample, prompt-mode proxy).
- Limits: one local model only; energy/bytes are proxies; not hardware-validated; not full 10k run.
- Evidence: experiments/real_inference/ollama/real_inference_summary.json, real_inference_log.jsonl

### Entry 012 - Final papers refreshed after completed Big Pickle run
- Time (local): around 12:07
- Action:
  - Updated `paper/research_paper.md` with final Big Pickle real-inference summary (500 questions, 1,000 real calls, proxy energy/latency, accuracy on known-validatable questions).
  - Regenerated final papers: `paper/research_paper.docx`, `paper/research_paper.pdf`, `patent/patent_draft.docx`, `patent/patent_draft.pdf`.
  - Regenerated figures in `figures/` (fig1-fig5).
- Result:
  - Final refreshed papers saved and generated.
  - Big Pickle final run summary saved at `experiments/real_inference/bigpickle/real_inference_summary.json` (500 Q / 1,000 calls; proxy energy only).
- Evidence:
  - `/Users/shwet/Device-A/research/energy-efficient-ai/paper/`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/patent/`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/figures/`

### Entry 013 - Formulas rewritten with best math notation + final docs/PDF regenerated
- Time (local): around 13:05
- Action:
  - Rewrote all formulas in `paper/research_paper.md` and `patent/patent_draft.md` using clean mathematical notation (Unicode math symbols: >=, <=, approx, dot, Sigma, in-set, tau, pi, alpha, superscript 2; no stray asterisk multiplication or sloppy comparison operators).
  - Final formulas used:
    - Landauer: `E_min >= k_B · T · ln(2)`
    - CMOS: `E_switch approx C · V^2`, `P_dyn = alpha · C · V^2 · f`
    - Task: `E_task = E_compute + E_data_movement + E_memory + E_control + E_overhead`, `E_total = PUE · E_IT`
    - Token: `E_token approx B_active · e_byte + MACs_active · e_mac + E_overhead`
    - J-ROUTE: `a*(x) = argmin_{a ∈ A(x)} E[J_total(x, a) | x] s.t. P(C(x, a) = 1 | x) >= tau`
    - Cascade: `E[J_total(x, a)] = Sigma_{i=1}^{k} P(reach_i | x, a) · E[J_i(x) | x]`
    - Success: `P(C = 1 | x, a) = Sigma P(reach_i, accept_i, correct_i | x, a)`
    - Practical: `a*(x) = argmin_{a ∈ A(x)} E[J(x, a)] s.t. p_cal(C = 1 | x, a) >= t_tau`
    - MDB-Sched: `min_pi E[BytesMoved_hi_cost(pi)] s.t. TTFT <= D_TTFT, TBT <= D_TBT`
    - BytesMoved: `BytesMoved = B_weights_load + B_KV_read + B_KV_write + B_KV_swap_or_spill + B_activation_spill`
    - KV: `B_KV approx 2 · L · d_kv · b · n_tokens`
  - Updated `scripts/paper_build/create_documents.py` to render bold, horizontal rules, lists, and math cleanly (no markdown artifacts, no backticks).
  - Added content to `## 8. Conclusion` of the research paper.
  - Regenerated final docs: `paper/research_paper.{md,docx,pdf}`, `patent/patent_draft.{md,docx,pdf}`; figures regenerated.
- Result:
  - Research paper PDF now 7 pages, single-column, clean headings/bullets/math/bold.
  - Patent draft PDF/DOCX clean.
- Evidence:
  - `/Users/shwet/Device-A/research/energy-efficient_ai/paper/research_paper.pdf` (typo path in note; actual: /Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper.pdf)
  - `/Users/shwet/Device-A/research/energy-efficient-ai/patent/patent_draft.pdf`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/scripts/paper_build/create_documents.py`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/scripts/paper_build/generate_figures.py`

### Entry 014 - LaTeX template created from Paper 1 formatting analysis
- Time (local): around 13:40
- Action:
  - Created complete LaTeX template: `/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper_latex.tpl.tex`
  - Template basis: Paper 1 formatting ("Energy-Aware Scheduling for Serverless LLM Serving on Shared GPUs", arXiv:2606.30391v1) per the PDF formatting analysis.
  - Settings: US Letter, two-column (multicol, gap ~22 pt, column width ~242 pt), margins left 0.74 in / right 0.72 in, Linux Libertine, 10 pt base (section 12 pt bold, subsection ~10-12 pt bold), justified text, compact single spacing, first-line indent, auto hyphenation.
  - Title block: centred title 20 pt bold; authors centred, two rows (3+2), affiliation under each.
  - Abstract: bold heading, content ~10 pt; placed in left column via multicols.
  - Equations: centred, numbered (n), italic variables, Greek math glyphs, s.t. constraints.
  - Tables: caption (number+title) above tabular, booktabs rules, compact. Figures: caption below, width=\columnwidth.
  - Page style: fancyhdr, no running header (Paper 1), page number bottom centre, small.
  - References: thebibliography, hanging indent, smaller font.
- Note: no LaTeX toolchain (pdflatex/tectonic) is installed in this environment; template is ready to compile elsewhere.
- Evidence:
  - `/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper_latex.tpl.tex`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/paper/`

### Entry 015 - Final papers with Big Pickle 500 completed run
- Time (local): around 14:10
- Action:
  - Verified Big Pickle run completed: 500 questions, 1,000 real LLM calls using opencode/big-pickle (experiments/real_inference/bigpickle/real_inference_log.jsonl, real_inference_summary.json).
  - Updated `paper/research_paper.md` section 5.3 with final Big Pickle summary numbers (always_small/large/heuristic_cascade/jroute_proxy: n=500, accuracy_on_known, avg_E_proxy_j, avg_latency_s).
  - Regenerated final papers: `paper/research_paper.{md,docx,pdf}` and `patent/patent_draft.{md,docx,pdf}`.
  - Figures already regenerated (fig1-fig5).
  - Updated work log and implementation log.
- Result:
  - All final deliverables saved and consistent.
  - Research paper PDF (7 pages) includes Big Pickle routing summary in section 6.1 Tables.
  - Patent draft PDF/DOCX regenerated.
- Evidence:
  - `/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper.pdf`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/patent/patent_draft.pdf`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/experiments/real_inference/bigpickle/real_inference_summary.json`

### Entry 015 - Final papers with Big Pickle 500 completed run
- Time (local): around 14:10
- Action:
  - Verified Big Pickle run completed: 500 questions, 1,000 real LLM calls using opencode/big-pickle (experiments/real_inference/bigpickle/real_inference_log.jsonl, real_inference_summary.json).
  - Updated `paper/research_paper.md` section 5.3 with final Big Pickle summary numbers (always_small/large/heuristic_cascade/jroute_proxy: n=500, accuracy_on_known, avg_E_proxy_j, avg_latency_s).
  - Regenerated final papers: `paper/research_paper.{md,docx,pdf}` and `patent/patent_draft.{md,docx,pdf}`.
  - Figures already regenerated (fig1-fig5).
  - Updated work log and implementation log.
- Result:
  - All final deliverables saved and consistent.
  - Research paper PDF (7 pages) includes Big Pickle routing summary in section 6.1 Tables.
  - Patent draft PDF/DOCX regenerated.
- Evidence:
  - `/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper.pdf`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/patent/patent_draft.pdf`
  - `/Users/shwet/Device-A/research/energy-efficient-ai/experiments/real_inference/bigpickle/real_inference_summary.json`

### Entry 016 - ParkEase-inspired formatting enhancement for research paper and patent
- Time (local): around 15:15
- Action:
  - Updated `paper/research_paper.md` with document control table (authors, affiliation, version, date, model, energy model, validation status) at the beginning, per ParkEase CP7 report style.
  - Added `---` horizontal rule separators between major document sections (Abstract, Document Control, Introduction, Proposed Work, Methods, Results, Conclusion, Instructions).
  - Improved section numbering format (e.g., "Section 1. Introduction", "Section 1.1 Motivation") for cleaner hierarchy.
  - Added document control table to `patent/patent_draft.md` with patent title, filing type, date, inventor, related art, technical field, prototype status, limitations.
  - Regenerated final papers: `paper/research_paper.{md,docx,pdf}` (7 pages) and `patent/patent_draft.{md,docx,pdf}` (3 pages).
  - Figures already regenerated (fig1-fig5).
  - Updated research paper content to reflect final Big Pickle 500-run summary in section 6.1 Tables.
- Result:
  - Research paper PDF now 7 pages with document control page, clean single-column layout, horizontal rule separators, improved section numbering, and Big Pickle results.
  - Patent draft PDF now 3 pages (1 document control + 2 content pages) with consistent formatting.
  - Both documents use the same formatting style inspired by the INT335 P07 ParkEase CP7 final project report.
- Evidence:
  - `/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper.pdf` (7 pages)
  - `/Users/shwet/Device-A/research/energy-efficient-ai/patent/patent_draft.pdf` (3 pages)
  - `/Users/shwet/Device-A/research/energy-efficient-ai/docs/notes/work-log.md` (Entry 016)
