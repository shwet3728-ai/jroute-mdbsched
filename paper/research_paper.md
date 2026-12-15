# Energy-Efficient LLM Serving: Gap-Filling Design with Quality-Constrained Routing and Memory-Locality Scheduling

**Document type:** Research paper draft (format-in-progress)  
**Location:** `/Users/shwet/Device-A/research/energy-efficient-ai/paper/`  
**Status:** Draft (final real-inference sample completed for Big Pickle 500; physics/math + proxy/sim + real samples; not physically validated)  
**Date:** 2026-12-06  

---

## Abstract

Large Language Model (LLM) serving energy consumption has become a central sustainability and cost problem. Existing LLM orchestration and serving methods often use proxy cost metrics, popularity-based selection, or Pareto heuristics, but they do not jointly enforce a calibrated quality threshold while minimizing end-to-end energy per correct answer. Separately, serving systems optimize latency/throughput or KV hit rate, but not a unified memory-distance-first energy objective.

This document proposes two gap-filling contributions:

1. **J-ROUTE:** Quality-constrained end-to-end energy routing. Objective: minimize `E[J_total(x, a) | x]` subject to `P(C(x, a) = 1 | x) ≥ τ`.
2. **MDB-Sched:** Memory-distance-first scheduling. Objective: minimize expected bytes moved on high-cost memory paths subject to SLO constraints.

We validate the math via exhaustive simulation/proxy runs, cross-check 10,000 questions against 71 corpus items, and collect real inference samples. This document is a design/implementation research draft; final publication quality requires full hardware-validated measurements.

---

## Document Control

| Property              | Value                                     |
| --------------------- | ----------------------------------------- |
| **Authors**           | Shwet Anand (primary); as per Device-A project |
| **Affiliation**       | Device-A research environment, MacBook Air M3 8GB |
| **Course/Project**    | Energy-Efficient AI Research (Device-A)    |
| **Version**           | v1.0 (final Big Pickle 500-run sample)    |
| **Date**              | 2026-12-06                                |
| **Primary Model**     | opencode/big-pickle (single local model)  |
| **Energy Model**      | Proxy: P_idle·latency + token terms       |
| **Hardware Validation** | Not performed (no NVML/DCGM on this M3) |

---

## 1. Introduction

### 1.1 Motivation

- LLM inference energy is dominated by data movement, model selection inefficiency, and poor locality.
- Gap 1: routing lacks explicit energy-per-correct-answer optimization with quality constraint.
- Gap 2: scheduling lacks memory-distance-first energy objective with causal energy attribution.

### 1.2 Scope

- Focus on LLM inference serving (not training).
- Covers energy modeling, routing, scheduling, measurement, validation.

### 1.3 Contributions

1. J-ROUTE formulation: quality-constrained energy minimization.
2. MDB-Sched formulation: memory-distance-first scheduling with bytes-to-joules model.
3. Math validation via PnC simulations and constraint checks.
4. Cross-validation corpus of 10,000 questions × 71 papers/patents.
5. Real inference samples with proxy metrics.

---

## 2. Background and Physics

### 2.1 Landauer Limit

`E_min ≥ k_B · T · ln(2)`

Meaning: `E_min` is the minimum theoretical energy for information erasure, `k_B` is the Boltzmann constant, `T` is the absolute temperature, and `ln(2)` is the information content of one bit. Purpose: physics floor for any irreversible computation.

### 2.2 CMOS Energy and Power

`E_switch ≈ C · V²`

`P_dyn = α · C · V² · f`

### 2.3 Task Energy Decomposition

`E_task = E_compute + E_data_movement + E_memory + E_control + E_overhead`

`E_total = PUE · E_IT`

### 2.4 LLM Inference Energy (Decode)

`E_token ≈ B_active · e_byte + MACs_active · e_mac + E_overhead`

---

## 3. Related Work (high level, from saved design doc)

- FrugalGPT, RouteLLM, Unified Routing/Cascading, GUIDE, etc.
- vLLM/PagedAttention, SGLang/RadixAttention, PEEK, Feather, HAServe, CacheWeaver.
- Festina, TokenJoule, etc.
- Reference: Cost-Aware Model Orchestration for LLM-based Systems (CAMO) — `/Users/shwet/Downloads/reserch0001.pdf`.

---

## 4. Proposed Work

### 4.1 J-ROUTE

Full formulation:

`a*(x) = argmin_{a ∈ A(x)} E[J_total(x, a) | x] s.t. P(C(x, a) = 1 | x) ≥ τ`

- Cascade energy:

`E[J_total(x, a)] = Σ_{i=1}^{k} P(reach_i | x, a) · E[J_i(x) | x]`

- Cascade success probability:

`P(C = 1 | x, a) = Σ P(reach_i, accept_i, correct_i | x, a)`

- Practical calibrated form:

`a*(x) = argmin_{a ∈ A(x)} E[J(x, a)] s.t. p_cal(C = 1 | x, a) ≥ t_τ`

The practical form replaces the true end-to-end energy with an estimate and uses a calibrated success probability.

### 4.2 MDB-Sched

Full formulation:

`min_π E[BytesMoved_hi_cost(π)] s.t. TTFT ≤ D_TTFT, TBT ≤ D_TBT`

- Bytes moved decomposition:

`BytesMoved = B_weights_load + B_KV_read + B_KV_write + B_KV_swap_or_spill + B_activation_spill`

- KV size approximation:

`B_KV ≈ 2 · L · d_kv · b · n_tokens`

### 4.3 Combined Design

J-ROUTE selects path; MDB-Sched places/batches; telemetry feeds back.

---

## 5. Methods and Validation

### 5.1 Math / PnC validation (Step 1)

- J-ROUTE v1/v2: 82,944 and 93,312 combinations; 0 violations; fallbacks handled.
- MDB-Sched: 768/795 cases; 0 violations; bytes/energy savings vs cold baseline in tested cases.

### 5.2 Crosscheck (Step 2)

- 10,000 questions × 71 corpus items = 710,000 pairs; 276,726 matched.

### 5.3 Real inference

- Ollama qwen2.5-coder:3b sample: 20 questions, 40 real LLM calls; routing proxy energies/latencies recorded.
- Big Pickle sample (final completed run): 500 questions, 1,000 real LLM calls using `opencode/big-pickle` on MacBook Air M3 8GB; routing directions evaluated.
- Energy: proxy only (P_idle*latency + token terms); not hardware-measured joules.
- Scheduling: proxy simulation (no real KV/HBM byte counters).

### 5.4 Validation checklist

- Math: dimensional consistency + constraint checks.
- Crosscheck: formula/topic matching.
- Real: deterministic expected/actual validation; proxy energy; single-model prompt-mode proxies.

---

## 6. Results and Tables/Figures

### 6.1 Tables

- J-ROUTE math results (v1/v2).
- MDB-Sched results.
- Crosscheck family/direction counts.
- Big Pickle final real-inference summary (500 Q, 1,000 calls):
  - always_small: n=500, accuracy_on_known=0.0178, avg_E_proxy_j=7.316688, avg_latency_s=0.901951
  - always_large: n=500, accuracy_on_known=0.0051, avg_E_proxy_j=8.022206, avg_latency_s=0.982126
  - heuristic_cascade: n=500, accuracy_on_known=0.0178, avg_E_proxy_j=14.356725, avg_latency_s=1.763216
  - jroute_proxy: n=500, accuracy_on_known=0.0051, avg_E_proxy_j=8.022206, avg_latency_s=0.982126

### 6.2 Figures

- Fig 1: Landauer.
- Fig 2: Energy model.
- Fig 3: Bytes model.
- Fig 4: Validation flow.
- Fig 5: Comparison.

---

## 7. Discussion and Limitations

- Single local model only; proxy energy.
- Not hardware-validated.
- Patent draft pending filing.

---

## 8. Conclusion

The proposed J-ROUTE and MDB-Sched formulations address two gaps in energy-efficient LLM serving: quality-constrained end-to-end energy routing and memory-distance-first bytes-moved scheduling. The underlying math was validated through exhaustive proxy simulations with zero constraint violations, the question corpus was cross-checked against the saved paper and patent corpus, and real local inference samples were collected. Full hardware-validated energy and byte measurements remain open.

---

## 9. Instructions for Writing This Paper (clear format guidance)

1. Use single-column layout (no 2-column side-by-side text).
2. Title block: Title, authors/affiliations, abstract, keywords, type.
3. Sections: Introduction, Background, Related Work, Method, Experiments/Results, Discussion, Conclusion, References.
4. Every formula gets term meanings, purpose, contribution.
5. Figures: Figure N with caption; tables: Table N with caption.
6. Validation: state math checks, crosscheck, real runs, hardware limits.

---

## 10. References

- Landauer principle
- CAMO / arXiv:2512.01099
- Energy-aware LLM routing: arXiv:2609.23085
- Unified routing/cascading: arXiv:2410.10347
- vLLM/PagedAttention: arXiv:2309.06180
- etc.

---

## How to Write the Patent Draft (clear instructions)

- Title, Field, Background, Summary, Brief description of drawings, Detailed description, Claims, Abstract.
- Include method claims for energy-constrained routing and memory-distance scheduling.
- Claims must be filed with patent office; this is a draft.

---

## Figures Instructions

- Generate figures from real data.
- Use single-column.
- Provide captions.

---

## End of Research Paper Draft Content

This file is the draft source; DOCX/PDF will be generated from this Markdown content.
