# 00 — Source Inventory (Stage 1)

**Project:** Energy-Efficient LLM Serving: Gap-Filling Design with Quality-Constrained Routing and Memory-Locality Scheduling  
**Author (manuscript):** Shwet Anand  
**Affiliation (manuscript):** Lovely Professional University (LPU)  
**Inventory date:** 2026-12-07  
**Scope inspected:** `/Users/shwet/Device-A/research/energy-efficient-ai/` (read-only inspection; no original files modified)

## 1. Inventory method
- Listed directories/files under `paper/`, `notes/`, `results/`, `implementation/`, `scripts/`, `metadata/`, `figures/`, `patent/`, `extracted/`.
- Read key project artifacts: `notes/source_inventory.json`, `docs/notes/work-log.md`, `docs/notes/implementation-log.md`, `notes/definitions-and-assumptions.md`, `notes/step1-math-check-report.md`, `notes/real-inference-run-status.md`, `experiments/simulation/results/*summary.json`, `experiments/corpus_crosscheck/results/*summary.json`, `experiments/real_inference/bigpickle/real_inference_summary.json`, `paper/research_paper.md`, `paper/main.tex`, section `.tex` files, scripts, and patent draft.
- Cross-checked critical numbers against saved JSON/CSV/log summaries and script definitions.

## 2. Source inventory

| Source filename | File type | What it contains | Relevant? | Manuscript section(s) | Verification status |
|---|---|---|---|---|---|
| `paper/research_paper.md` | Markdown manuscript draft | Earlier complete draft (7-page content equivalent): abstract, intro, background, proposed J-ROUTE/MDB-Sched, methods, results, limitations, references list. | Yes (primary draft source) | Front matter, Abstract, Intro, Background, Method, Results, Discussion, Limitations, Conclusion | Partially verified (claims must be checked against logs/summaries) |
| `paper/main.tex` | LaTeX main | Two-column-style LaTeX skeleton; title/author/abstract; inputs section files 01,02,03,04,05,06,07,08,09,10 (specific names). | Yes (template/base) | All sections (structure) | Partially verified (compiles not tested; toolchain not found) |
| `paper/sections/01_introduction.tex` | LaTeX section | Introduction draft (motivation/scope/contributions). | Yes | 1. Introduction | Partially verified |
| `paper/sections/02_background.tex` | LaTeX section | Background/physics (Landauer, CMOS, task energy, KV basics). | Yes | 2. Background | Partially verified |
| `paper/sections/03_related_work.tex` | LaTeX section | Related work draft referencing FrugalGPT/RouteLLM/CAMO/GreenLLM/VoltanaLLM/DynamoLLM/Aegaeon/MuxServe/Dilu/ServerlessLLM/CacheWeaver etc. | Yes (but citation quality must be verified) | 3. Related Work | Partially verified / citation verification needed |
| `paper/sections/04_problem_formulation.tex` | LaTeX section | Problem formulation, notation, J-ROUTE/MDB-Sched objectives. | Yes | 4. Problem Formulation | Partially verified |
| `paper/sections/05_architecture.tex` | LaTeX section | Proposed system architecture (J-ROUTE + MDB-Sched + telemetry). | Yes | 5. Architecture | Partially verified (contains proposed components) |
| `paper/sections/06_math_model.tex` | LaTeX section | Mathematical model/algorithms/derivations (long). | Yes | 6. Mathematical Model | Partially verified (math needs audit) |
| `paper/sections/07_implementation.tex` | LaTeX section | Implementation/methodology draft. | Yes | 7. Implementation/Methodology | Partially verified |
| `paper/sections/08_experiments.tex` | LaTeX section | Experimental results draft; includes Big Pickle/Ollama/J-ROUTE/MDB-Sched/crosscheck numbers. | Yes | 8. Results | Partially verified against summaries |
| `paper/sections/09_discussion.tex` | LaTeX section | Discussion draft. | Yes | 9. Discussion | Partially verified |
| `paper/sections/10_conclusion.tex` | LaTeX section | Conclusion draft. | Yes | 11. Conclusion | Partially verified |
| `paper/sections/02_related_work.tex` | LaTeX section (alternate) | Alternate related-work draft; overlapping with 03_related_work. | Caution (duplicate/alternate) | 3. Related Work (source material only) | Unverified for use; not in main.tex |
| `paper/sections/03_problem_formulation.tex` | LaTeX section (duplicate name) | Alternate problem formulation file (naming conflict with 04). | Caution (duplicate/conflict) | 4. Problem Formulation (source only) | Unverified; not in main.tex |
| `paper/sections/04_methodology.tex` | LaTeX section (alternate) | **Conflicting content**: describes Festina/LUT/EWR/H100 two-tier system, not this project's implemented J-ROUTE/MDB-Sched evidence. | No for claims; useful only as formatting caution | None (do not use as evidence) | **Unverified/conflicting with project evidence** |
| `paper/sections/05_mathematical_model.tex` | LaTeX section (alternate) | Alternate math model; also contains Festina/LUT references in places. | Caution | 6. Math (mine carefully) | Unverified/conflicting |
| `paper/sections/06_implementation.tex` | LaTeX section (alternate) | Alternate implementation; includes Festina/H100/pyNVML claims not matching actual M3 proxy setup. | No for claims | None | **Conflicting/unverified** |
| `paper/sections/07_experiments.tex` | LaTeX section (alternate) | Alternate experiments; includes Festina/H100/Aegaeon baselines not in project results. | No for claims | None | **Conflicting/unverified** |
| `paper/sections/08_discussion.tex` | LaTeX section (alternate) | Alternate discussion. | Caution | 9. Discussion (source only) | Unverified |
| `paper/sections/09_limitations.tex` | LaTeX section | Limitations draft. | Yes | 10. Limitations/Future Work | Partially verified |
| `paper/references.bib` | BibTeX | 21-entry bibliography (Landauer, CMOS, JouleSort, CAMO, RouteLLM, Unified routing, vLLM, SGLang, PEEK, HAServe, CacheWeaver, Festina, TokenJoule, etc.). | Yes (base) | References | Partially verified (metadata needs citation audit) |
| `paper/research_paper_latex.tpl.tex` | LaTeX template | Formatting template (US Letter, two-column, Libertine, figure/table/equation conventions). | Yes (format reference) | Formatting | Verified as local template file |
| `paper/research_paper.pdf` | PDF | Previously generated 7-page draft PDF. | Yes (artifact) | Reference artifact | Generated artifact; not source of truth |
| `paper/research_paper.docx` | DOCX | Previously generated editable draft DOCX. | Yes (artifact) | Reference artifact | Generated artifact; not source of truth |
| `paper_draft_sections.txt` | Text notes | Draft section-writing instructions mentioning "Festina" and H100 profiling details (not this project's evidence). | No (conflicting prompt notes) | None | Conflicting with actual project |
| `gap-filling-energy-efficient-llm-serving.md` | Markdown | Root design/draft document. | Yes (background context) | Intro/Problem/Method context | Partially verified |
| `gap-filling-energy-efficient-llm-serving.pdf` | PDF | Root draft PDF. | Low (artifact) | None | Generated artifact |
| `patent/patent_draft.md` | Markdown | Patent draft (2 method claims; J-ROUTE/MDB-Sched). | Yes (separate deliverable context) | Patent context; not main paper evidence | Partially verified |
| `patent/patent_draft.pdf` / `.docx` | PDF/DOCX | Generated patent artifacts. | Yes (artifacts) | Patent deliverables | Generated artifacts |
| `notes/source_inventory.json` | JSON | Existing short evidence inventory (10 items, categories A-F style). | Yes | Evidence register seed | Verified as existing file |
| `docs/notes/work-log.md` | Markdown log | Chronological project log (Entries 001-016). Contains key claims, run counts, limitations. | Yes | Method/Results/Limitations provenance | Partially verified (primary process log) |
| `notes/definitions-and-assumptions.md` | Markdown | Tight definitions/assumptions for formulas, units, boundaries, J-ROUTE/MDB-Sched terms. | Yes (important) | 4. Formulation, 6. Math, 7. Method | Verified as source; assumptions must be carried forward |
| `notes/step1-math-check-report.md` | Markdown report | Step 1 math/PnC simulation report with parameter sets, counts, interpretation, limitations. | Yes (key evidence) | 7. Method, 8. Results, 10. Limitations | Verified against Step 1 JSON summaries |
| `notes/real-inference-run-status.md` | Markdown status | Real inference run status: Ollama qwen2.5-coder:3b sample (20Q/40 calls), Big Pickle context, proxy limitations. | Yes | 7. Method, 8. Results, 10. Limitations | Verified |
| `notes/step2-task-trace-selection-draft.md` | Markdown draft | Step 2 draft/interpretation; states not executed as drafted plan; includes intended direction matrix. | Yes (context) | Method/Limitations (what was/wasn't executed) | Verified as draft |
| `notes/reference-reserch0001-outline.md` | Markdown | Outline/notes for `reserch0001.pdf` (CAMO paper) and formatting/structure observations. | Yes (reference context) | 3. Related Work, formatting reference | Partially verified |
| `notes/reference-reserch0001-outline.pdf` | PDF | PDF form of outline. | Low | None | Artifact |
| `notes/download-validation-plan.md` | Markdown | Download/validation plan for papers/patents. | Context | Method provenance | Verified |
| `notes/downloads/papers-patents-library-report.pdf` | PDF report | Library download report. | Context | Corpus provenance | Artifact |
| `notes/figures_flowchart_summary.txt` | Text | Figure/flowchart summary notes. | Context | Figures | Verified |
| `notes/templates/step-record-template.md` | Template | Template for step records. | Low | Process only | Verified |
| `notes/downloads/*_log*` | Logs | ArXiv/paper download logs. | Context | Corpus provenance | Raw logs |
| `docs/notes/implementation-log.md` | Markdown log | Implementation status log (IMPL-001..012). | Yes | Method/implementation provenance | Verified |
| `implementation/step1_math_simulation/run_math_simulation.py` | Python script | J-ROUTE v1 Cartesian-product simulation. | Yes (evidence of method) | 7. Method, 8. Results | Verified by inspection |
| `implementation/step1_math_simulation/run_math_simulation_v2.py` | Python script | J-ROUTE v2 simulation with clearer cascade semantics. | Yes | 7. Method, 8. Results | Verified by inspection |
| `implementation/step1_math_simulation/run_mdbsched_sensitivity.py` | Python script | MDB-Sched sensitivity v1. | Yes | 7. Method, 8. Results | Verified by inspection |
| `implementation/step1_math_simulation/run_mdbsched_sensitivity_v2.py` | Python script | MDB-Sched sensitivity v2. | Yes | 7. Method, 8. Results | Verified by inspection |
| `implementation/step1_math_simulation/README.md` | README | Step 1 run instructions/notes. | Context | Method | Verified |
| `implementation/step2_task_trace/` | Directory | Empty (no task/trace generator files present). | Important gap | Method/Limitations | Verified empty |
| `implementation/step3_jroute/` | Directory | Empty. | Important gap | Implementation status | Verified empty |
| `implementation/step4_mdbsched/` | Directory | Empty. | Important gap | Implementation status | Verified empty |
| `experiments/simulation/results/jroute_math_simulation_summary.json` | JSON summary | J-ROUTE v1: 82,944 total, 67,584 feasible, 15,360 fallback, 0 violations; chosen single only. | Yes (key evidence) | 8. Results | **Verified** |
| `experiments/simulation/results/jroute_math_simulation_v2_summary.json` | JSON summary | J-ROUTE v2: 93,312 total, 77,760 feasible, 15,552 fallback, 0 violations; chosen single only. | Yes (key evidence) | 8. Results | **Verified** |
| `experiments/simulation/results/mdbsched_math_simulation_summary.json` | JSON summary | MDB-Sched grid: 768 cases, 768 feasible, 0 violations/fallback, bytes saved 768/768, proxy energy saved 768/768, min-bytes==min-energy 768/768. | Yes (key evidence) | 8. Results | **Verified** |
| `experiments/simulation/results/mdbsched_sensitivity_v2_summary.json` | JSON summary | MDB-Sched sensitivity v2: 27 cases, min-bytes==min-energy 27/27, no divergence observed. | Yes | 8. Results / Limitations | **Verified** |
| `experiments/simulation/results/step1_summary.json` | JSON summary | Step 1 aggregate (if present). | Yes | 8. Results | Partially verified (file exists) |
| `experiments/simulation/results/*.csv` | CSV data | Row-level simulation outputs (J-ROUTE v1/v2, MDB-Sched, sensitivity). | Yes (supporting data) | Appendix/analysis support | Files present; sampled/summary-verified |
| `experiments/corpus_crosscheck/results/questions_10k.jsonl` | JSONL dataset | 10,000 generated questions with direction/family/expected/validation type. | Yes | 7. Method, 8. Results | **Verified count/structure** |
| `experiments/corpus_crosscheck/results/questions_10k_summary.json` | JSON summary | 10,000 questions; 5 directions; 14 families. | Yes | 7. Method | **Verified** |
| `experiments/corpus_crosscheck/results/questions_10k_crosschecked.jsonl` | JSONL | Per-question crosscheck results against corpus. | Yes | 8. Results / analysis | File present; summary-verified |
| `experiments/corpus_crosscheck/results/questions_10k_crosscheck_matrix.csv` | CSV | Compact per-question crosscheck matrix. | Yes | 8. Results | File present |
| `experiments/corpus_crosscheck/results/crosscheck_summary.json` | JSON summary | 10,000 questions × 71 corpus items = 710,000 pairs; 276,726 matched. Notes keyword/topic relevance, not correctness. | Yes (key evidence) | 8. Results | **Verified** |
| `experiments/corpus_crosscheck/results/corpus_crosscheck_summary.csv` | CSV | Per-corpus match coverage. | Yes | 8. Results | File present |
| `experiments/corpus_crosscheck/results/family_crosscheck_summary.csv` | CSV | Per-family match stats. | Yes | 8. Results | File present |
| `experiments/real_inference/ollama/real_inference_summary.json` | JSON summary | Ollama qwen2.5-coder:3b sample: 20 questions, 40 calls; proxy metrics; all routing directions identical accuracy 0.375 in that sample. | Yes | 8. Results / Limitations | **Verified** |
| `experiments/real_inference/ollama/real_inference_log.jsonl` | JSONL log | Row-level Ollama sample logs. | Yes | 8. Results | File present; sampled |
| `experiments/real_inference/bigpickle/real_inference_summary.json` | JSON summary | Big Pickle sample: 500 questions, 1,000 calls; proxy metrics; jroute_proxy identical to always_large. | Yes (key evidence) | 8. Results | **Verified** |
| `experiments/real_inference/bigpickle/real_inference_log.jsonl` | JSONL log | 500 row-level Big Pickle records (2 real calls/question). | Yes | 8. Results / audit | **Verified (500 lines, structure inspected)** |
| `experiments/corpus_crosscheck/results/figures_metadata.json` | JSON | Figure metadata. | Context | Figures | File present |
| `results/step3/`, `results/step4/` | Empty dirs | No results. | Gap | Limitations | Verified empty |
| `scripts/experiments/generate_10k_questions.py` | Python script | Generates 10k questions and deterministic expected answers/validation types. | Yes | 7. Method | Verified by inspection |
| `scripts/experiments/crosscheck_questions_corpus.py` | Python script | Cross-checks 10k questions against corpus index using concept/topic keyword matching. | Yes | 7. Method | Verified by inspection |
| `scripts/experiments/run_real_llm_sample.py` | Python script | Ollama real-inference sample; 2 calls/question; proxy energy formula; routing/scheduling proxy directions. | Yes | 7. Method | Verified by inspection |
| `scripts/experiments/run_real_llm_sample_bigpickle.py` | Python script | Big Pickle real-inference sample via `opencode run --model opencode/big-pickle`; 2 calls/question; proxy energy. | Yes | 7. Method | Verified by inspection |
| `scripts/build_corpus_index.py` + other scripts | Python scripts | Corpus collection/index/manifest/report utilities. | Context | Corpus provenance | Present |
| `data/metadata/corpus_index.json` | JSON index | 71 corpus rows (52 papers, 19 patents) with extracted text. | Yes | 7. Method / 8. Cross-check | **Verified** |
| `metadata/papers_download_manifest.json/csv/jsonl` | Manifest files | Paper download/validation manifest. | Context | Corpus provenance | Present |
| `data/metadata/patents_top100_seed.json` | JSON | Patent candidate seed records/URLs (not 100 patent PDFs). | Context / limitation | Corpus/limitations | Present |
| `data/literature/extracted_text/*.txt` | Extracted text | Extracted paper texts (corpus). | Context/supporting | Corpus provenance | Present |
| `extracted/papers_invalid/*` | Invalid extracts | Invalid/removed paper extracts. | Context | Data quality | Present |
| `figures/fig1_landauer.png` ... `fig5_comparison.png` | PNG figures | Existing generated figures. | Yes (existing visuals) | Figures (to be redesigned as needed) | Present; source/editable provenance limited |
| `/Users/shwet/Downloads/reserch0001.pdf` | External reference PDF | CAMO paper (Cost-Aware Model Orchestration for LLM-based Systems), arXiv:2512.01099v2. Used as format/related-work reference. | Yes (reference) | 3. Related Work, formatting | **Verified PDF exists locally** |

## 3. Key findings from Stage 1 (must drive manuscript)

### Verified evidence (usable)
- **J-ROUTE v1:** 82,944 total combinations, 67,584 feasible, 15,360 fallback, 0 violations (from `experiments/simulation/results/jroute_math_simulation_summary.json`).
- **J-ROUTE v2:** 93,312 total combinations, 77,760 feasible, 15,552 fallback, 0 violations (from `experiments/simulation/results/jroute_math_simulation_v2_summary.json`).
- **MDB-Sched grid:** 768 cases, 768 feasible, 0 fallback, 0 violations; bytes saved vs cold baseline 768/768; proxy energy saved 768/768; min-bytes==min-energy 768/768 (from `experiments/simulation/results/mdbsched_math_simulation_summary.json`).
- **MDB-Sched sensitivity v2:** 27 cases, min-bytes==min-energy 27/27, no divergence observed (from `experiments/simulation/results/mdbsched_sensitivity_v2_summary.json`).
- **Corpus cross-check:** 10,000 questions × 71 corpus items = 710,000 pairs; 276,726 matched (from `experiments/corpus_crosscheck/results/crosscheck_summary.json`). Script confirms this is keyword/topic/concept relevance matching, **not answer correctness**.
- **Ollama sample:** 20 questions, 40 real calls, qwen2.5-coder:3b, M3 8GB; proxy energy only (from `experiments/real_inference/ollama/real_inference_summary.json`).
- **Big Pickle sample:** 500 questions, 1,000 real calls, `opencode/big-pickle`, M3 8GB; proxy energy only (from `experiments/real_inference/bigpickle/real_inference_summary.json` and 500-line log).

### Critical contradictions / risks
- **Conflicting alternate LaTeX sections exist** (`04_methodology.tex`, `05_mathematical_model.tex`, `06_implementation.tex`, `07_experiments.tex`, parts of others) containing **Festina/H100/EWR/LUT/NVLink/Always-smallest baseline** claims not supported by this project's saved results. These must NOT be used as evidence.
- **J-ROUTE Big Pickle result shows no improvement:** `jroute_proxy` is identical to `always_large` for all 500 records (`jroute chose large 500/500`; 500/500 identical metrics). This must be reported transparently.
- **Heuristic cascade worse on proxy:** same `accuracy_on_known` as `always_small` (0.0178) but higher proxy energy/latency (14.36 J / 1.76 s vs 7.32 J / 0.90 s).
- **`accuracy_on_known` is low and narrow:** 0.0178/0.0051; based on 393 known-validatable and 107 unknown (corpus_lookup) rows in Big Pickle sample; "correct" is string/numeric match to expected for specific question types, not general task accuracy.
- **Energy is proxy only:** `E_proxy = P_idle*latency + K_out*out_tokens + K_in*in_tokens` with constants `P_idle=8.0`, `K_out=0.02`, `K_in=0.005` (same in both scripts). No NVML/DCGM/physical power measurement.
- **MDB-Sched 768/795:** 768 evaluated grid cases + 27 sensitivity cases reported separately; total 795 mentioned in notes. Must be reported as 768/795 evaluated with 27 unresolved/unaccounted in the original 795 framing (and explained precisely).
- **Step 3/4 implementation dirs and results are empty.**
- **No LaTeX toolchain detected** (`pdflatex`/`xelatex`/`tectonic` not checked as installed in this session; prior log indicates unavailable). PDF compilation may be blocked locally.
- **Reference verification incomplete:** only `reserch0001.pdf` confirmed locally. Other cited papers need metadata verification before final reference list.

## 4. Stage 1 decision
- Stage 1 inventory: **complete**.
- Next required stage before manuscript generation: **Stage 2 evidence verification register** (and continue with Stage 3 gap/contribution validation). Manuscript drafting will not proceed until evidence register is complete.
