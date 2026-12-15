# Patent Draft — Energy-Constrained LLM Routing and Memory-Distance-First Serving

**Document type:** Patent draft (format-in-progress)  
**Location:** `/Users/shwet/Device-A/research/energy-efficient-ai/patent/`  
**Status:** Draft only — not filed  
**Date:** 2026-12-06  

---

## Title

**Energy-Constrained LLM Routing and Memory-Distance-First Serving for Efficient Inference**

## Field

The present disclosure relates to systems and methods for energy-efficient machine learning inference, specifically LLM serving.

## Background

LLM inference energy consumption and scheduling inefficiencies remain. Existing systems use proxy cost metrics or latency-based scheduling without joint quality-energy constraint or memory-distance-first bytes-moved minimization.

## Summary

Proposed methods:

1. Quality-constrained energy routing (J-ROUTE).
2. Memory-distance-first scheduling (MDB-Sched).

## Brief Description of Drawings

- FIG. 1: Energy model diagram.
- FIG. 2: Bytes moved / memory hierarchy diagram.
- FIG. 3: Validation flow diagram.
- FIG. 4: Comparison table/diagram.

## Detailed Description

### Energy-Constrained Routing

`a*(x) = argmin_{a ∈ A(x)} E[J_total(x, a) | x] s.t. P(C(x, a) = 1 | x) ≥ τ`

### Memory-Distance-First Scheduling

`min_π E[BytesMoved_hi_cost(π)] s.t. TTFT ≤ D_TTFT, TBT ≤ D_TBT`

### Claims Draft

1. A method for energy-efficient LLM routing, comprising: determining an expected end-to-end energy for candidate actions; selecting an action minimizing energy subject to a calibrated quality threshold; and reporting Joules per correct answer.
2. A method for memory-distance-first serving, comprising: computing a bytes-moved proxy deltaB; selecting a placement minimizing deltaB subject to SLO; and attributing energy via bytes-to-joules model.

## Abstract

Proposed systems and methods for energy-efficient LLM serving via quality-constrained routing and memory-distance-first scheduling.

---

## Document Control

| Property              | Value                                     |
| --------------------- | ----------------------------------------- |
| **Patent Title**      | Energy-Constrained LLM Routing and Memory-Distance-First Serving for Efficient Inference |
| **Filing Type**       | Provisional patent draft (not filed)      |
| **Date**              | 2026-12-06                                |
| **Primary Inventor**  | Shwet Anand (Device-A research)           |
| **Related Art**       | J-ROUTE: quality-constrained routing; MDB-Sched: memory-distance-first scheduling |
| **Technical Field**   | LLM inference serving, energy efficiency, model routing |
| **Prototype Status**  | Laptop-only proxy runs (M3 8GB, no NVML/DCGM) |
| **Limitations**       | Single model only; proxy energy; not hardware-validated |

---

## How to Write This Patent Draft (clear instructions)

- Follow standard patent sections.
- Use diagrams/figures where needed.
- Claims must be filed with patent office; this is a draft.
- Include technical details from J-ROUTE/MDB-Sched.

---

## End of Patent Draft Content

This file is the draft source; DOCX/PDF will be generated from this Markdown content.
