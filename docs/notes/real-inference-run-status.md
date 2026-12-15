# Real Inference Run Status

Date: 2026-12-06
Status: RUNNING (sample)

## What user agreed to
User agreed to run "Real LLM inference for 10k × all directions (40k+ real runs)" despite local limits.

## What is actually runnable on this laptop
- MacBook Air M3 8GB, no NVIDIA/NVML.
- Local model available: `qwen2.5-coder:3b` via Ollama (only one model installed).
- Real inference is possible but slow for full 10k x directions.

## Real run started
- Script: `scripts/experiments/run_real_llm_sample.py`
- Command: `SAMPLE_N=20 python3 scripts/experiments/run_real_llm_sample.py` (smoke/sample run)
- Output/log: `experiments/real_inference/ollama/real_inference_log.jsonl`
- Summary: `experiments/real_inference/ollama/real_inference_summary.json`

## Method (honest)
- 2 real Ollama calls per question (`small` prompt mode, `large` prompt mode) because only one local model is installed.
- Routing directions computed per question: `always_small`, `always_large`, `heuristic_cascade`, `jroute_proxy`.
- Scheduling directions computed per question as proxy: `no_locality`, `kv_only`, `weight_only`, `mdb_unified`.
- Energy is proxy (`P_idle*latency + token terms`), not hardware-measured joules.
- This is a sampled real-inference + proxy-direction run, not full physical validation.

## Full 10k command (slow)
`SAMPLE_N=10000 python3 scripts/experiments/run_real_llm_sample.py`

## Required for true 10k x all directions physical validation
- Multiple real models (small/medium/large)
- GPU server with NVML/DCGM (power) and memory counters
- Defined acceptance tests per question and real end-to-end J_total logging
