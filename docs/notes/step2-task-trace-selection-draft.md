# Step 2 Draft - Task + Prefix-Sharing Trace Selection (Pending confirmation)

Date: 2026-12-06  
Status: **Draft (NOT executed)**  
Rule: no run before user confirms “go step 2”.

## User constraint (as written)
- “make it 10k question with every direction 10k means 10k every question with validation”

## Interpretation (needs confirmation)
To avoid guessing wrong, this draft uses the safest explicit interpretation:

- **10,000 questions total** (coding/QA task)
- **Every question has validation** (deterministic ground truth: expected answer and/or test pass/fail)
- **Every direction** = evaluated under all routing/scheduling directions/policies (not 10k per direction unless confirmed):
  - Gap 1 directions: `always-small`, `always-large`, `heuristic-cascade`, `J-ROUTE`
  - Gap 2 directions: `no-locality`, `KV-only`, `weight-only`, `unified-MDB-Sched`

If you meant **10,000 questions per direction** (e.g., 40,000+), confirm and I will scale the plan/files.

## Proposed Step 2 selection (laptop-realistic, M3 8GB)

### A. Coding/QA task (10,000 validated questions)
- Task type: **deterministic Python coding-QA** (function implementation / output prediction / bug-fix QA) with unit-test validation.
- Size: **10,000 questions**.
- Format (planned): `jsonl` (one record per question).
- Fields per question:
  - `id`, `direction_tag`, `prompt`, `input`, `expected_output` or `tests`, `difficulty`, `prefix_group`, `ground_truth_hash`
- Validation per question (required):
  - schema validation (all required fields present)
  - deterministic answer/test validation (pass/fail)
  - duplicate check (hash)
  - difficulty/category distribution check
- Source/license:
  - Primary: locally generated deterministic dataset (reproducible generator script) + optional small public seed problems (license recorded per source).
  - This avoids unverifiable claims and gives 10k fully validated items.

### B. Prefix-sharing trace (10,000 requests)
- Trace size: **10,000 requests**.
- Format: `jsonl`.
- Prefix-sharing design:
  - shared system prompt prefix families (e.g., 5-50 shared prefixes)
  - variable user suffix per question
  - prefix lengths (tokens/chars proxy): short/medium/long
- Validation per request:
  - schema validation
  - prefix_group exists
  - prefix reuse ratio computed
  - request-to-question mapping valid
- Prefix-reuse metric (planned):
  - `prefix_reuse = shared_prefix_tokens / total_prefix_tokens`
  - also report per-group reuse distribution

### C. Why this fits M3 8GB
- Dataset/trace generation + validation: yes.
- Real 10k LLM inference on large models: no (too slow/heavy).
- So Step 2 will prepare+validate data/trace and run small proxy/simulation; real model inference will be sampled or simulated unless you approve a small sample run.

## PnC / directions to cover (planned)

### J-ROUTE directions (Gap 1)
- D1 always-small
- D2 always-large
- D3 heuristic cascade
- D4 J-ROUTE (quality-constrained)

### MDB-Sched directions (Gap 2)
- S1 no-locality
- S2 KV-only
- S3 weight-only
- S4 unified (KV + weight + spill)

### Validation matrix (planned)
- 10,000 questions × 4 routing directions = 40,000 evaluated rows (simulation/proxy unless small real sample)
- 10,000 trace requests × 4 scheduling directions = 40,000 evaluated rows
- Every row gets validation fields: input_valid, output_valid, correctness_valid (or proxy), latency_valid, energy_or_proxy_valid

## Files to create when confirmed (“go step 2”)
- `implementation/step2_task_trace/generate_10k_task.py`
- `implementation/step2_task_trace/generate_10k_trace.py`
- `implementation/step2_task_trace/validate_10k_task_trace.py`
- `experiments/corpus_crosscheck/results/task_10k.jsonl`
- `experiments/corpus_crosscheck/results/trace_10k.jsonl`
- `experiments/corpus_crosscheck/results/validation_report.json`
- `notes/step2-task-trace-selection.md` (final record)

## Confirmation needed
Reply with one of these:
- `go step 2` = proceed with **10,000 total questions**, each validated, evaluated across every direction.
- `go step 2 10k per direction` = proceed with **10,000 questions per direction** (larger).
