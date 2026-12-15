# Reference Layout Analysis

## References inspected (actual PDFs)
1. `data/literature/pdfs/012_2512.01099v2.pdf` — *Cost-Aware Model Orchestration for LLM-based Systems* (EuroMLSys'26/arXiv v2, 9 pages, US Letter 612x792 pt).
2. `data/literature/pdfs/001_2609.23085v1.pdf` — *Measured Joules, Learned Routes...* (arXiv, 16 pages, US Letter 612x792 pt).
3. `data/literature/pdfs/018_2309.06180v1.pdf` — *Efficient Memory Management for Large Language Model Serving with PagedAttention* (vLLM, 16 pages, US Letter 612x792 pt).

## Observed characteristics (from pdfinfo/pdftotext/font inspection)
- **Page size:** US Letter, 8.5 x 11 in (612 x 792 pt) for all inspected references.
- **Orientation:** Portrait.
- **Columns:** 2-column academic layout on body pages; title/author block spans full width on first page.
- **Fonts (embedded):** Libertine family common in arXiv/ACM-like LaTeX builds (LinLibertineT/TI/TB/BI, LinBiolinumT), with math fonts (txsys/LibertineMathMI) and Times-Roman appears in some resource dictionaries.
- **First page composition:** Full-width title, centered authors/affiliations, then abstract/keywords; body starts in 2 columns below front matter.
- **Section hierarchy:** Numbered section headings (1, 1.1 etc.), bold/regular hierarchy, compact spacing.
- **Figures/tables:** Placed near first reference; captions below figures / above tables; figure/table widths fit column or full width.
- **References:** Numbered IEEE/ACM-like compact list.
- **Page density:** Balanced; no large accidental gaps after abstract (body continues in columns).

## Design decisions for this paper
- **Template selected:** IEEEtran conference, US Letter, 10pt, two-column (`\documentclass[conference,letterpaper,10pt]{IEEEtran}`) — a coherent, stable academic system (matches requested IEEE format and reference page geometry).
- **Margins/columns:** IEEEtran defaults (US Letter conference layout) used for consistency; do not mix with ACM margins.
- **Typography:** Times-compatible (IEEEtran default). Body 10pt, section headings small caps/IEEE style, captions 8pt.
- **Spacing fixes applied:** float placement `[!htbp]` to avoid large first-page gaps; figure widths constrained to `0.96\columnwidth`; tables `[!htbp]`; no manual blank-line spacing.
- **White-space rule:** No decorative gaps; keep headings with following text; keep captions attached to floats.
- **Fallback used where needed:** DOCX built with matching US Letter margins (0.75in) and 0.2in column gap because TeX-compilation of DOCX is not possible; content kept identical.

## Notes / limits
- Exact margin/leading micro-measurements were not pixel-measured from rendered reference overlays (no GUI measurement tool in this session); page size/fonts/structure were verified from PDF metadata/fonts/text extraction.
- The final PDF was TeX-compiled (tectonic/IEEEtran) and visually checked for overflow/gap causes structurally; no AI-watermark or decorative styling added.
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
