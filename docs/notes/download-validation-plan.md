# Download + Validation Plan (Papers & Patents)

Date: 2026-12-06  
Location: `/Users/shwet/Device-A/research/energy-efficient-ai/`

## User request (interpreted)
- Download related research papers: top 100.
- Download related patents: top 100 (“patients” interpreted as patents; will confirm by context).
- Save in this place.
- Extract all text from each PDF/docs (target 200 files).
- Create a simple PDF.
- Save every related information found, with validation (not random).
- Validate mathematically where possible.

## Reality/constraints (must be honest)
- This laptop/environment can download open-access files via scripts (`curl`, APIs). 
- Some papers are paywalled (no legal free PDF). Some patent PDFs may require browser/session or have restricted access.
- “Top 100” must be defined by an explicit ranking rule; otherwise it is arbitrary.
- Full 200-PDF download/extraction may be limited by time, rate limits, and access. Every item will be logged with status (downloaded/not downloaded/blocked/paywalled) and validation evidence.

## Relevance scope (what counts as “related”)
Project topic: **energy-efficient LLM inference/serving**, especially:
- Gap 1: energy-aware routing/model selection/cascading (min Joules per correct answer / quality-constrained)
- Gap 2: memory-locality/bytes-moved/KV-cache/weight placement/scheduling for energy in LLM serving
- Supporting: LLM inference energy measurement, power/energy profiling, datacenter GPU inference energy, PUE/facility (secondary)

## Validation rules (non-random)

### A. Inclusion validation (must pass)
A record is included only if:
1. **Source is identifiable** (DOI/arXiv ID/patent number/official URL).
2. **Metadata is retrievable** from a primary/index source (arXiv API, Crossref/Semantic Scholar/OpenAlex/USPTO/Google Patents page metadata).
3. **Relevance score >= threshold** (defined below) based on title+abstract/claims text.

### B. Relevance score (mathematical/explicit)
For each candidate document `d`, compute:

`R(d) = 3*T_core(d) + 2*T_support(d) + 1*A_terms(d) - 3*N_terms(d)`

Where:
- `T_core(d)` = number of core term-groups matched in title (0..6)
- `T_support(d)` = number of support term-groups matched in title (0..5)
- `A_terms(d)` = number of term-groups matched in abstract/summary (0..11)
- `N_terms(d)` = number of negative/off-topic term-groups matched (0..n)

Core term-groups (title-weighted):
- LLM/inference/serving
- energy/power/joule/carbon
- routing/cascade/model selection
- KV cache
- memory locality/data movement/bytes
- scheduling/batching/placement

Support term-groups:
- GPU/datacenter
- latency/SLO/TTFT
- quantization (only if energy/inference context)
- profiling/measurement
- accelerator/hardware (only if energy/inference context)

Negative term-groups (penalty): training-only (no inference), chemistry/medical drug patents unrelated to computing, generic “energy” grid/power electronics not about AI compute, etc.

**Include if:** `R(d) >= 4` and at least one core LLM/inference/serving term and one energy/power term.  
**Tie-break ranking:** higher `R(d)`, then has PDF available, then newer year, then citation count (if available), then alphabetical ID.

This makes selection auditable (not random).

### C. Download validation
For each downloaded file:
- record URL, HTTP status, content-type, file size bytes, SHA256.
- PDF magic check: file starts with `%PDF`.
- duplicate check by SHA256.
- extraction check: text extracted length > minimum (or mark “scanned/image PDF/no text layer”).

### D. Patent validation
- Patent number/ID must be parseable.
- Title/abstract/assignee/date/source URL recorded.
- Relevance score uses title+abstract/claims snippet (when available).
- Mark legal status/source confidence.

## Output structure
- `data/literature/pdfs/` downloaded paper PDFs
- `patents/pdfs/` downloaded patent PDFs (if accessible)
- `metadata/papers.jsonl` / `metadata/patents.jsonl` / CSV manifests
- `data/literature/extracted_text/` `.txt` extracted text per file
- `extracted/patents/` `.txt` extracted text per file
- `notes/downloads/` logs, ranking tables, validation report
- `results/` summary JSON/CSV
- A simple combined PDF report

## Execution order
1. Build query list and scoring script.
2. Collect candidate papers from arXiv API (open) + web search metadata.
3. Collect candidate patents from public patent sources/web search metadata.
4. Score, rank, select top 100 + top 100 by rule.
5. Download accessible PDFs/docs.
6. Extract text from all downloaded files.
7. Generate manifests + simple PDF report.
8. Log everything (including failures).
