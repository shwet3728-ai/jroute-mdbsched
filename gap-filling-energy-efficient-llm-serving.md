# Energy-Efficient LLM Serving: Gap-Filling Design Document

- **Location (Device A):** `/Users/shwet/Device-A/research/energy-efficient-ai/gap-filling-energy-efficient-llm-serving.md`
- **Status:** Draft v0.1 (design/proposal; not yet experimentally validated)
- **Date:** 2026-12-06
- **Scope:** Fill two specific gaps in energy-efficient AI inference/serving with explicit math, measurable objectives, and an evaluation plan.

---

## 1. Executive Summary

AI energy cost is dominated by **how much work is executed** and **how far data moves**. Prior work already covers (a) energy/cost-aware LLM routing and (b) locality/energy-aware serving schedulers. The remaining gaps are not new physics, but missing *exact objectives + guarantees + end-to-end causal measurement*.

This document defines two proposed contributions:

1. **J-ROUTE (proposed):** a quality-constrained router that minimizes **expected end-to-end Joules per correct answer**.
2. **MDB-Sched (proposed):** a **memory-distance/bytes-moved-first** scheduler that co-optimizes KV and weight locality under SLO constraints, with measured Joule/token attribution.

The unified claim to test:

> Reduce end-to-end Joules per useful answer by (1) routing to the least-energy path that satisfies a calibrated quality constraint, and (2) scheduling execution to minimize high-cost memory movement.

---

## 2. Problem Statement

Given an LLM workload (queries/requests over time), maximize useful capability per joule:

```text
Goal: minimize energy per useful outcome
      subject to quality and latency/service constraints
```

Useful outcomes:
- **Routing:** correct answer / acceptable response.
- **Serving:** token/request completed within SLO.

Constraints:
- Quality: `P(correct) >= tau` (or task metric >= target)
- Latency: `TTFT <= D_TTFT`, `TBT <= D_TBT` (or E2E SLO)
- Feasibility: model fits memory, tool/context available.

---

## 3. What We Know (Established Base)

### 3.1 Physics / energy anchors

**Landauer limit (irreversible bit erasure):**

$$
E_{min} \ge k_B T \ln 2
$$

At $T=300K$, $E_{min} \approx 2.87\times 10^{-21}\,\mathrm{J/bit}$ (0.00287 fJ/bit). This is far below practical computing costs.

**CMOS dynamic switching:**

$$
E_{switch} \sim C V^2, \qquad P_{dyn} = \alpha C V^2 f
$$

**System energy decomposition:**

$$
E_{task}=E_{compute}+E_{data\_movement}+E_{memory}+E_{control}+E_{overhead}
$$

$$
E_{total\_facility}=PUE \cdot E_{IT}, \qquad E_{cooling}\approx E_{IT}(PUE-1)
$$

**Practical anchor (order-of-magnitude):** data movement often costs much more than compute (on-chip SRAM << HBM/DRAM << off-chip/remote). This makes memory distance a primary optimization target.

### 3.2 LLM inference energy model (known)

For decode (simplified):

$$
E_{token} \approx B_{model,active}\cdot e_{byte,mem} + 2P_{active}\cdot e_{mac} + E_{overhead}
$$

- $B_{model,active}$ = bytes of active weights touched
- $P_{active}$ = active parameters
- $e_{byte,mem}$ = effective energy/byte at the memory level hit
- $e_{mac}$ = effective energy per MAC-equivalent

This explains why small-batch decode is frequently memory-bound.

### 3.3 Known levers (already present)

| Lever | Effect | Typical mechanism |
|---|---|---|
| Quantization | reduces bytes/ops | FP16 -> FP8/INT8/INT4 |
| Distillation/smaller models | reduces work | task-specialized small model |
| MoE/sparsity | reduces active params | top-k experts / structured sparsity |
| Routing/cascading | avoids big model when unnecessary | small-first, escalate on uncertainty |
| Batching | amortizes weight reads | larger effective batch |
| Speculative decoding | reduces expensive steps | draft+verify |
| KV/prefix reuse | avoids recompute/memory traffic | prefix cache/radix trees |
| Better memory/hardware | lowers $e_{byte}$ | HBM, SRAM, PIM/CIM, DVFS/SM tuning |

### 3.4 Prior work (relevant, non-exhaustive)

**Routing/cascading / model selection (quality-cost/energy):**
- FrugalGPT (Chen et al., 2023) — LLM cascade/cost-quality.
- RouteLLM (Ong et al., 2024) — strong/weak model routing.
- Dekoninck et al., "A Unified Approach to Routing and Cascading for LLMs" (ICLR/MLR 2025) — formal routing+cascading.
- Smirnova et al., **GUIDE** (arXiv:2512.01099, 2025) — quantitative energy-aware model selection; energy budget + Pareto (accuracy, energy).
- Siddiqui et al., "Learning to Route for Energy-Efficient LLM Serving" (arXiv:2609.23085, 2026) — router trained on measured correctness/latency/power/GPU energy.
- Islam, "Energy-Aware Routing for Multi-Agent LLM Inference" (Doria, 2025) — direct NVML energy measurements.
- TU Delft thesis, "Multi-Model Routing for Energy-Efficient LLM Code Generation" (2025) — energy-aware routing framework.
- EnergyRoute (Scientific Reports, 2026) — energy-based uncertainty routing/tiering.

**Serving/locality/energy scheduling:**
- vLLM / PagedAttention (Kwon et al., 2023) — KV memory management + continuous batching.
- SGLang / RadixAttention (Zheng et al., 2023/2024) — prefix/KV reuse.
- PEEK (arXiv:2607.02525, 2026) — predictive KV cache management / locality-aware.
- Feather (arXiv:2605.06046, 2026) — prefix-homogeneity batching.
- CacheWeaver (arXiv:2606.19667, 2026) — cache-aware ordering.
- HAServe (arXiv:2605.08581, 2026) — horizon-aware scheduling + memory co-design.
- Festina (arXiv:2606.30391, 2026) — energy-aware serverless LLM scheduling (DVFS/SM/batching/migration) under SLO.
- TokenJoule (arXiv:2611.31509) — energy modeling.

---

## 4. Gap Analysis (What is missing)

## Gap 1 — Routing objective/guarantee gap

### What exists
Energy/cost-aware routing and cascades exist; some use measured energy and improve accuracy-energy tradeoffs.

### What is missing
1. **Explicit constrained objective** is uncommon:
   - common: score/Pareto/budget/penalty
   - missing: `min E[J/answer] s.t. P(correct) >= tau`
2. **Calibrated quality guarantee** is missing (scores are often uncalibrated).
3. **End-to-end joules** often incomplete (router/retry/tool/cascade overhead omitted).
4. **Uncertainty-aware expected-cost tree** not consistently used.
5. **Standard evaluation** missing: violation rate at $\tau$, J/answer, J/correct answer.

## Gap 2 — Memory-distance-first scheduling gap

### What exists
KV/prefix locality schedulers exist; energy-aware schedulers exist.

### What is missing
1. **Primary objective is not bytes-moved/memory-distance** (usually latency/throughput/hit-rate or power control).
2. **No causal bytes -> joules proof** on real traces.
3. **KV locality and weight residency/locality are not unified** in one first-class objective.
4. **Measurement gap:** HBM bytes + power + J/token + SLO reported together, with attribution.
5. **Tradeoff characterization missing:** fairness/tail latency/fragmentation when locality-first conflicts with SLO.

---

## 5. What New We Are Putting In (Proposed Contributions)

## 5.1 Contribution A: J-ROUTE (Joules-constrained quality router)

**New (proposed) framing:** select model/path by *minimum expected end-to-end joules* subject to a *calibrated quality constraint*.

$$
a^*(x)=\arg\min_{a\in\mathcal{A}(x)} \mathbb{E}[J_{total}(x,a)\mid x]
\quad \text{s.t.}\quad \mathbb{P}(C(x,a)=1\mid x)\ge \tau
$$

Where:
- $x$ = query/request
- $\mathcal{A}(x)$ = feasible actions (models/cascades/tool paths)
- $C(x,a)=1$ = correct/acceptable
- $\tau$ = quality target

**Cascade expected energy (explicit):**

$$
\mathbb{E}[J_{total}(x,a)] = \sum_{i=1}^{k} \mathbb{P}(\text{reach }i \mid x,a)\, \mathbb{E}[J_i(x)\mid x]
$$

**Cascade quality:**

$$
\mathbb{P}(C=1\mid x,a)=\sum_{i=1}^{k} \mathbb{P}(\text{reach }i, \text{accept }i, \text{correct }i \mid x,a)
$$

**End-to-end joules (measured):**

$$
J_{total}=J_{router}+J_{prefill}+J_{decode}+J_{verify}+J_{tools}+J_{retry/escalation}+J_{network/host\_overhead}
$$

**Practical deploy rule (calibrated):**

$$
\hat a(x)=\arg\min_{a\in\mathcal{A}(x)} \hat J(x,a)\quad \text{s.t.}\quad \hat p_{cal}(C=1\mid x,a)\ge t_{\tau}
$$

$t_{\tau}$ is selected on a calibration set to control observed violation risk.

**Why this is a gap-fill (not a claim of brand-new field):**
- existing work: energy-aware routing/tradeoffs
- proposed addition: explicit constrained objective + calibrated threshold + end-to-end J/correct-answer + violation-rate evaluation

## 5.2 Contribution B: MDB-Sched (Memory-Distance/Bytes-moved-first scheduler)

**New (proposed) framing:** make memory distance / high-cost bytes moved the *primary scheduling objective*, under SLO constraints.

$$
\min_{\pi} \mathbb{E}[BytesMoved_{hi\_cost}(\pi)]
\quad \text{s.t.}\quad TTFT \le D_{TTFT},\; TBT \le D_{TBT},\; \text{fairness/queue bounds}
$$

**Data-movement energy model:**

$$
E \approx \sum_{\ell} N_{bytes,\ell}\,e_{\ell} + E_{compute} + P_{static}\cdot T
$$

Memory hierarchy levels $\ell \in \{SRAM, HBM, DRAM, NVLink/CXL, PCIe/remote\}$ with $e_{SRAM} \ll e_{HBM} \ll e_{remote}$.

**Byte decomposition:**

$$
BytesMoved = B_{weights,load} + B_{KV,read} + B_{KV,write} + B_{KV,swap/spill} + B_{activation,spill}
$$

**LLM-specific terms (approx.):**

$$
B_{KV} \approx 2 \cdot L \cdot d_{kv} \cdot b \cdot n_{tok}
$$

- $L$ = layers, $d_{kv}$ = KV dimension (per token total), $b$ = bytes per element, $n_{tok}$ = tokens read/written

Weight term (decode, per model instance):

$$
B_{weights} \approx \frac{W_m}{B_{eff}} + \mathbb{1}[cold\_load]W_m
$$

$B_{eff}$ = effective number of requests sharing resident weights in the batch/window.

**Marginal placement score (proposed):**

$$
\Delta B(r,g)=\mathbb{1}[cold\_model(g)]W_m + KVmiss(r,g) + Spill(r,g) - PrefixReuse(r,g)
$$

$$
g^*(r)=\arg\min_{g\in Feasible(r)} \Delta B(r,g)
$$

Feasible means SLO/memory/queue constraints satisfied.

**Why this is a gap-fill:**
- existing work: prefix/KV locality or energy-aware DVFS scheduling
- proposed addition: unified bytes-moved primary objective (KV+weights+spill) + causal attribution to measured Joules/token

---

## 6. Unified System Design (How both fit together)

```text
Incoming request x
   |
   v
[J-ROUTE]  -- chooses model/cascade path a (min E[J], quality-calibrated)
   |
   v
[MDB-Sched] -- places/batches request (min delta bytes moved, SLO-feasible)
   |
   v
Execution (GPU pool)
   |
   v
Telemetry + Audit
  - Joules, power trace
  - HBM bytes / cache counters
  - TTFT/TBT/E2E
  - correctness/quality
   |
   v
Offline calibration/reprofiling
```

### Control loops
- **Per request (ms):** route + place.
- **Per batch/step (ms-s):** local batching/KV admission.
- **Per minute/hour:** recalibrate energy/quality predictors.
- **Per deployment change:** reprofiling.

### Decision interfaces (minimal)

```text
RouteDecision = {request_id, path, est_J, est_quality, threshold, reason}
PlaceDecision = {request_id, gpu_id, batch_id, est_delta_bytes, est_ttft, reason}
```

---

## 7. Measurement & Instrumentation Plan

## 7.1 Energy measurement (ground truth)

GPU/host energy by power integration:

$$
J = \int_{t_0}^{t_1} P(t)\,dt \approx \sum_{s=1}^{N} P_s \Delta t
$$

Sources (planned): NVML/DCGM/Zeus for GPU power; host CPU/RAPL if available; PUE factor for facility-level reporting.

Report:
- J/request
- J/correct answer
- J/token
- average power, peak power

## 7.2 Bytes/data movement measurement

Collect per request/batch where supported:
- GPU HBM read/write bytes (DCGM/Nsight/Profiler counters)
- KV cache hit/miss, evictions, swaps
- model load/cold-start events
- prefix shared tokens / reuse ratio

Derived metrics:

$$
\text{bytes/token} = \frac{BytesMoved}{tokens_{out}}
$$

$$
\text{reuse} = \frac{tokens_{prefix,shared}}{tokens_{prefix,total}}
$$

## 7.3 Causal attribution model (key to filling Gap 2)

We test whether energy reduction is explained by memory movement:

$$
\Delta J \approx e_{HBM}\cdot \Delta B_{HBM} + P_{static}\cdot \Delta T + \Delta E_{compute} + \epsilon
$$

A gap-filling result requires: $\Delta B_{HBM}$ down and $\Delta J/token$ down at equal SLO/quality.

## 7.4 Quality measurement (Gap 1)

Per task:
- exact match / F1 / pass@1 / human/LLM-judge (task-appropriate)
- calibration metrics (ECE/Brier) for correctness predictor
- constraint violation rate: $\Pr[\hat a \text{ violates } P(correct)\ge\tau]$

---

## 8. Evaluation Protocol

## 8.1 Baselines

**Routing baselines:**
- Always-large model
- Always-small model
- Small-first cascade (heuristic)
- RouteLLM/FrugalGPT-style cost-quality router (or faithful proxy)
- GUIDE-like energy-aware selector (proxy/budget/Pareto)

**Scheduling baselines:**
- vLLM default continuous batching
- SGLang/RadixAttention prefix-aware baseline
- Locality-off variant of MDB-Sched (ablation)
- Optional energy-aware baseline (Festina-like policy class) where comparable

## 8.2 Experiments

### A. Routing (Gap 1)
- Sweep $\tau$ (quality threshold)
- Measure: J/answer, J/correct, accuracy, violation rate, latency, escalation rate
- Success criteria:
  1. violation rate <= target (calibrated)
  2. lower J/correct than baselines at same quality

### B. Scheduling (Gap 2)
- Replay real traces (mixed prefix-sharing workloads)
- Measure: bytes/token, J/token, TTFT/TBT, p95, throughput
- Ablations: KV-only locality, weight-only locality, unified (KV+weights), no-locality
- Success criteria:
  1. lower bytes/token
  2. lower J/token at equal/better SLO attainment
  3. attribution supports bytes-driven savings

### C. End-to-end
- J-ROUTE + MDB-Sched vs best single-component baselines
- Report total Joules/useful answer.

## 8.3 Acceptance metrics (initial targets)

These are **targets**, not claims:
- Gap 1: >=20% lower J/correct at matched quality (task-dependent), violation rate controlled.
- Gap 2: >=10% lower HBM bytes/token and measurable J/token reduction at equal SLO on prefix-heavy traces.
- End-to-end: multiplicative gains consistent with $E_{new}=E_{old}\prod g_i$.

---

## 9. Risks and Limitations

- **Calibration risk:** correctness predictors may be miscalibrated under distribution shift.
- **Confounders:** DVFS, batching, and static power can mask/imitate memory savings.
- **Counter availability:** not all GPUs expose identical byte counters; methodology must be hardware-specific.
- **Tail-latency risk:** locality-first packing can increase queueing delay/fairness issues.
- **Low-reuse workloads:** prefix/KV locality gains shrink when prompts are unique.
- **Rebound effect:** cheaper inference can increase total usage/energy.
- **No new physics:** gains are system-level; hard limits remain (thermodynamics, device noise, precision, memory).

---

## 10. What "Done" Looks Like (Gap-Filling Checklist)

### Gap 1 done when
- [ ] objective implemented exactly as `min E[J] s.t. P(correct)>=tau`
- [ ] calibration/validation shows controlled violation rate
- [ ] end-to-end joules measured (incl. router/escalation/retry)
- [ ] J/correct-answer improved vs baselines at matched quality

### Gap 2 done when
- [ ] scheduler uses bytes-moved/memory-distance as primary objective
- [ ] HBM bytes and Joules measured on same runs
- [ ] SLOs held (or tradeoff explicitly shown)
- [ ] ablation proves locality contribution (KV and/or weight)

---

## 11. Next Steps (Immediate)

1. **Pick benchmark tasks/traces** (one coding QA task, one chat/RAG trace with prefix sharing).
2. **Build measurement harness** (NVML/Zeus power logger + request-level accounting).
3. **Implement J-ROUTE baseline** (small/large/cascade + calibrated threshold).
4. **Implement MDB-Sched simulator/heuristic** (delta-bytes scoring over KV+weight residency).
5. **Run A/B + ablations** and produce the first bytes-vs-joules plot.

---

## 12. Reference Links (starting set)

- Landauer principle: https://en.wikipedia.org/wiki/Landauer%27s_principle
- GUIDE (energy-aware model selection): https://arxiv.org/abs/2512.01099
- Learning to Route for Energy-Efficient LLM Serving: https://arxiv.org/abs/2609.23085
- Unified Routing and Cascading for LLMs: https://arxiv.org/abs/2410.10347
- RouteLLM: https://arxiv.org/abs/2406.18665
- FrugalGPT: https://arxiv.org/abs/2305.05176
- Energy-Aware Routing for Multi-Agent LLM Inference (Doria): https://www.doria.fi/handle/10024/195821
- EnergyRoute: https://www.nature.com/articles/s41598-026-49886-1
- PagedAttention / vLLM: https://arxiv.org/abs/2309.06180
- SGLang / RadixAttention: https://arxiv.org/abs/2312.07104
- PEEK: https://arxiv.org/abs/2607.02525
- Feather: https://arxiv.org/abs/2605.06046
- HAServe: https://arxiv.org/abs/2605.08581
- CacheWeaver: https://arxiv.org/abs/2606.19667
- Festina: https://arxiv.org/abs/2606.30391
- TokenJoule: https://arxiv.org/abs/2611.31509
- CAMEL (energy-aware LLM inference): https://arxiv.org/abs/2508.09173

---

## 13. Provenance / Honesty Note

This document is a **synthesis + design proposal**. It combines known physics, known systems techniques, and published routing/scheduling work into a specific gap-filling plan. It **does not claim a validated new invention** until the measurement and evaluation checklist above is completed with reproducible results.
