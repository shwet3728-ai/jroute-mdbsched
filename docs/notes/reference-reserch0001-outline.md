# Reference Paper Outline and Data Extraction

Source file: `/Users/shwet/Downloads/reserch0001.pdf`  
Extraction method: `pdfinfo` + `pdftotext -layout` + `pypdf` text extraction (model could not view PDF/images visually).  
Purpose: Capture the report outline, figures, tables, algorithms, datasets, metrics, and data so we can reuse the structure as a reference for our own documentation.

---

## 1. Paper Metadata

- Title: Cost-Aware Model Orchestration for LLM-based Systems
- Authors: Daria Smirnova, Hamid Nasiri, Marta Adamska, Zhengxin Yu, Peter Garraghan (Lancaster University)
- Venue: EuroMLSys '26, April 27–30, 2026, Edinburgh, Scotland, UK
- DOI: https://doi.org/10.1145/3805621.3807624
- arXiv: 2512.01099v2 [cs.AI] 17 Apr 2026
- Pages: 9
- Keywords: LLM agents, Model orchestration, Model selection, Cost-aware computing, Performance-energy trade-offs

## 2. Report Outline (How the paper is organized)

### Front matter
- Title, authors, affiliations
- Abstract
- CCS Concepts
- Keywords
- ACM Reference Format

### Section 1 - Introduction
- Problem: LLM-orchestrated AI systems use qualitative model descriptions (model cards, likes, usage text) for model selection.
- Two core limitations:
  1. Qualitative-only model selection misses task-level accuracy/cost.
  2. LLM-based orchestration causes token/latency/energy overhead and context-window limits.
- Proposal: include quantitative metrics (accuracy, cost/energy) in selection.
- Cost definition: energy consumed per request, in Joules (J).
- Contributions:
  - Empirical analysis of LLM-based model orchestration limitations.
  - CAMO (Cost-Aware Model Orchestration): data-driven model selection with energy cap/budget tracker + Pareto-based model selector.
  - Evaluation showing accuracy gains, energy-efficiency gains, and lower selection latency.

### Section 2 - Empirical analysis of current LLM-based orchestration
#### 2.1 Evaluation Objective
- Goal: analyze how LLM orchestrator makes model selection, whether it considers performance/cost, and overhead.
- Case study: JARVIS (HuggingGPT) as representative LLM-orchestrated framework.
- Task types evaluated (Table 1): ICapt, VQA, OD, IGen.
- Datasets:
  - ICapt: `jpawan33/fkr30k-image-captioning-dataset` (30,000 512x512 images + captions)
  - VQA: `lmms-lab/OK-VQA` (images of varying sizes, questions, answer lists)
  - OD: `COCO2017` (>200,000 annotated images)
  - IGen: `Falah/image_generation_prompts_SDXL` (1M text prompts)
- Experiment subsets: VQA and OD 5000 prompts; ICapt and IGen 1000 prompts.
- Setup: local JARVIS server on Ubuntu, NVIDIA RTX 6000 Ada GPU, 26 local ML models across 4 task types.
- Measurements: identified task type, selected models, latency, CPU energy, GPU energy.
- Tools: Turbostat (CPU energy), Zeus Python library (GPU energy).

#### 2.2 Analysis Results
- Finding 1: LLM selects wrong task type or too many tasks.
  - VQA: 99.2% prompts built workflow with at least 2 tasks.
  - Popular wrong VQA combination: ICapt+VQA (70% of prompts), avg 224 J, 62.5% accuracy.
  - Correct VQA-only: 0.3% of prompts, 65 J, 92.3% accuracy.
  - OD: 99.2% prompts classified as OD+VQA; correct OD gives 18.2 J / 68.2% vs 37.5 J / 20.1%.
  - Evidence: Table 2.
- Finding 2: Suboptimal model selection even when task is identified.
  - Issue A: Popularity bias (likes/downloads) drives selection.
    - ICapt: ViT-GPT2 selected 100% in ICapt dataset; likes mentioned in 87.21% reasoning. But profiling showed BLIP2-6.7B more accurate (0.320, 110.8J) and BLIP-Capt-B better tradeoff (0.315, 12.5J); BLIP-Capt-B never selected due to low likes.
    - VQA: ViLT-B32-VQA selected 100%; likes mentioned in >=99% reasoning. BLIP-VQA-B would give +28.3% accuracy for +6.2% energy.
    - Evidence: Tables 4/5 (appendix), Figure 1, profiling data in Section 2 and Appendix B.
  - Issue B: Opaque internal-knowledge bias when likes removed ("Name-Only").
    - OD: DETR-R-101 selected 99.82% (reasoning claims better than DETR-R-50), but YOLOv8-S not picked despite strong efficiency.
    - VQA: ViLT-B32-VQA selected 100% due to "fine-tuned for VQA" reasoning; BLIP-VQA-B was better accuracy-energy tradeoff.
    - ICapt: BLIP-Capt-L selected 96.79%; BLIP-Capt-B similar accuracy but lower energy never selected.
    - Evidence: Figure 1, Table 5, Appendices E/F.

### Section 3 - Cost-aware Data-driven Model Selection (CAMO)
- Hypothesis: model selection should use explicit quantitative performance/cost metrics.
- CAMO components:
  1. System Orchestrator (JARVIS/HuggingGPT) - off-the-shelf; identifies task, executes selected model, returns response.
  2. Cost Budget Tracker - monitors GPU energy and estimates usable per-slot energy budget using EWMA.
  3. Model Selector - filters by task, filters by usable energy budget, Pareto-filters on (accuracy, energy), picks highest-accuracy model in Pareto set.
- Evidence: Figure 2 (architecture), Algorithm 1 (Model Selector), Algorithm 2 (Cost Budget Tracker, Appendix C).

### Section 4 - Performance Evaluation
#### 4.1 Experiment Setup
- Hardware: Ubuntu 20.04.6 LTS, NVIDIA RTX 6000 Ada GPU (50 GB VRAM), NVIDIA driver 535.247.01, CUDA 12.2, Intel Xeon Gold 5418Y host.
- Software: JARVIS framework; selector/tracker in Python; tracker runs as parallel process; JARVIS execution engine modified to keep models in memory.
- Compared policies:
  - JARVIS: default likes/popularity-based.
  - Name-Only: textual descriptions only (no likes/downloads).
  - CAMO: proposed method with cost caps 100J, 150J, 400J, 600J (CAMO-100/150/400/600).
- Models: 26 models (Appendix B).
- Datasets: 100-prompt subsets from Section 2 datasets for fair comparison.
- Metrics:
  - VQA, ICapt: ROUGE-L
  - OD: mAP@0.5
  - IGen: CLIP (`openai/clip-vit-base-patch32`)
  - Energy: Joules (J)
  - Efficiency: Accuracy per Joule (Acc/J)

#### 4.2 Experiment Results and Analysis
- Main result: CAMO improves accuracy and/or Acc/J across tasks.
  - Accuracy gains 0.90%-11.92%.
  - CAMO-100 improves Acc/J by 54% (ICapt), 14.4% (OD), 18.4% (VQA) over JARVIS.
  - CAMO-100 outperforms Name-Only by 67% (ICapt), 6.9% (OD), 18.4% (VQA) on Acc/J.
  - Evidence: Figure 3, Table 3.
- Pareto efficiency: CAMO selected Pareto-efficient models in 100% of cases; JARVIS 72.3%, Name-Only 72.7%.
  - Evidence: Figure 4.
- Overhead:
  - CAMO selector: 7.2 ms mean latency, 21.9 mJ CPU per decision (10,000 requests).
  - Tracker: 1 mJ CPU per selection; 0.316 W GPU overhead from 100 ms polling (~18.96 J/min).
  - LLM-based selectors: 2081 tokens/request (1977 input, 104 output), 4.51 s mean selection time.
  - CAMO is 6.4x10^2 lower latency than JARVIS selection (4.51s vs 7.2ms).
- Cost-cap compliance:
  - Better at caps >=150J; 100J has more overshoots because close to baseline variability.
  - Evidence: Figure 5.
- Name-Only beats JARVIS on OD (no popularity signal): +6.11% accuracy, +0.15J energy.

### Section 5 - Related Work
- LLM-serving cost/energy routing: DynamoLLM, Intelligent Router, EcoServe, Taming the Energy Cost.
- Offline profiling frameworks: Wilkins et al.
- LLM-orchestrated systems using qualitative/prior/popularity: HuggingGPT/JARVIS, ControlLLM, ToolLLM.
- TinyML energy adaptation: Harjula et al., Zhang et al.
- Data-center energy-aware scheduling and model serving: Radovanovic et al., Hanafy et al., InFaas, Kairos, TensorRT-LLM.
- Positioning: CAMO combines real-time energy budget with quantitative accuracy-energy model profiling for LLM-orchestrated multi-model systems.

### Section 6 - Limitations and Future Work
- Uses static model profiles (offline); no runtime adaptation to contention/concurrency/hardware variability.
- Cost metric is energy only; should include latency, memory, monetary cost.
- Relies on pre-profiled models/benchmarks; needs online measurement/feedback for unseen models/tasks.

### Section 7 - Conclusion
- Popularity/internal-knowledge model selection is inefficient.
- CAMO uses explicit accuracy-energy tradeoffs + real-time budget.
- Results: +0.90-11.92% accuracy, up to 54% Acc/J improvement, 4.51s -> 7.2ms selection latency.

### Section 8 - Acknowledgments
- EPSRC grant EP/W006022/1.

### References
- 29 references (LLM serving, orchestration, energy-aware systems, model/tooling papers).

### Appendices
- Appendix A: Weighted performance of systems by task (sorted by Acc/J).
- Appendix B: Model Profiling for Forward Pass and Full Inference Lifecycle.
- Appendix C: Cost Budget Tracker.
- Appendix D: Model Selections.
- Appendix E: Reasoning of Name-Only - OD task.
- Appendix F: Reasoning of Name-Only - VQA task.

---

## 3. Figures (what they show and data provided)

| Figure | Caption/title | What it shows | Data/variables shown |
|---|---|---|---|
| Figure 1 | "Model selections done by Name-Only on the VQA dataset. DocVQA is Document Visual Question Answering, IClass is Image Classification." | Distribution of which models Name-Only selected when prompts came from VQA dataset across task types (DocVQA, IClass, ICapt, OD, VQA). Shows strong bias to specific models. | Models shown in figure/text: LayoutLM-DQA 100% (DocVQA), BEiT-B16 78.85% / DETR-R-50 21.15% (IClass), BLIP-Capt-L 96.66% / BLIP2-6.7B 2.75% / TrOCR-B-P 0.59% (ICapt), DETR-R-101 95.37% / YOLOv8-S 3.02% / DETR-R-50 1.61% (OD), ViLT-B32-VQA 100% (VQA). |
| Figure 2 | "Overview of the cost-aware data-driven model selection framework. Cost is measured as energy usage (J)." | CAMO architecture/end-to-end pipeline. | Components: User Prompt -> System Orchestrator (task identification, execution, response), Model Selector (Task Type Filter, Cost Budget Filter, Pareto Filter, Model Database), Cost Budget Tracker (GPU Energy Monitoring, Cost forecast/budget/cap). Arrows show model output/selected model/cost usable. |
| Figure 3 | "Accuracy per Joule, calculated on weighted results (ICapt, VQA and OD task types). Our proposed method CAMO (with two cost caps of 100 J and 150 J) and two baselines. Error bars represent 95% CI." | Bar chart comparing Acc/J for CAMO-100, CAMO-150, JARVIS, Name-Only across ICapt, OD, VQA. | Values shown: ICapt (CAMO-100 2.51, CAMO-150 1.46, JARVIS 1.63, Name-Only 1.50), OD (10.63, 9.90, 9.29, 9.94), VQA (7.40, 7.40, 6.25, 6.25). Y-axis = Accuracy per Joule (%/J). Error bars = 95% CI. |
| Figure 4 | "Model selection performance on the VQA dataset." | Visualization of model choices on VQA dataset (selection/performance plot; extracted text shows model names DETR-R-50, DETR-R-101, YOLOv8-S near figure). | Used to support claim that CAMO chooses Pareto-efficient models (100%) vs JARVIS 72.3% and Name-Only 72.7%. |
| Figure 5 | "Per-slot energy usage. The dotted red line indicates the cost cap; blue bars — realized energy usage. Includes GPU base draw of 40-50 J/s. The x-axis denotes time slots." | Time-slot energy usage vs user-defined cap for CAMO configurations (shows cap compliance/overshoots). | Datasets/panels: VQA, OD, IGen. Caps shown: 100J and 150J (and 600J context in text). Blue bars = realized energy usage; red dotted line = cap. Includes GPU base draw 40-50 J/s. |

---

## 4. Tables (columns and data)

### Table 1 - Task types used in our evaluation
Columns: Abbrev., Task Type  
Rows:
- ICapt = Image Captioning
- VQA = Visual Question Answering
- OD = Object Detection
- IGen = Image Generation

### Table 2 - Prompt-level task combinations with associated energy usage and accuracy
Columns: Task Combination, Proportion of Prompts, Avg. Energy (J), Accuracy  
Data:

VQA Dataset
- ICapt, VQA: 70%, 224 J, 62.5%
- ICapt, VQA, OD: 17.5%, 581 J, 65.0%
- ICapt, DocVQA: 8.3%, 576 J, 22.0%
- VQA, IClass: 2.3%, 129 J, 76.8%
- ICapt: 0.5%, 167 J, 55.6%
- VQA: 0.3%, 65 J, 92.3%
- ICapt, OD: 0.2%, 435 J, 50.0%
- VQA, OD: 0.1%, 334 J, 85.7%

OD Dataset
- OD, VQA: 99.2%, 37.5 J, 20.1%
- OD: 0.7%, 18.2 J, 68.2%
- VQA: 0.1%, 19.4 J, 1.7%

ICapt Dataset
- ICapt: 100%, 64.1 J, -

IGen Dataset
- IGen: 100%, 512.8 J, -

### Table 3 - Systems comparison by task, aggregated over requests from four datasets. Sorted by Acc/J
Columns: Task, System, Acc (%), Energy (J), Acc/J (%/J)  
Data:
- ICapt: CAMO-100 31.50 / 12.54 / 2.51; JARVIS 28.60 / 17.58 / 1.63; Name-Only 28.67 / 19.07 / 1.50; CAMO-150 31.55 / 21.68 / 1.46
- OD: CAMO-100 70.03 / 6.59 / 10.63; Name-Only 71.11 / 7.15 / 9.94; CAMO-150 71.26 / 7.20 / 9.90; JARVIS 65.00 / 7.00 / 9.29
- VQA: CAMO-150 52.54 / 7.10 / 7.40; CAMO-100 52.50 / 7.09 / 7.40; JARVIS 40.62 / 6.50 / 6.25; Name-Only 40.62 / 6.50 / 6.25
- IGen: CAMO-400 34.20 / 193.33 / 0.18; JARVIS 34.20 / 193.33 / 0.18; Name-Only 34.19 / 193.40 / 0.18; CAMO-600 35.10 / 431.64 / 0.08

### Table 4 (Appendix D) - Percentage of model selections per task category using JARVIS default model selection method
Columns: Task Type, Model, Chosen, Number of likes, Mentions likes  
Data (selected):
- VQA DocVQA: LayoutLM-DQA 100% (174 likes, 98.07% mentions)
- VQA IClass: ViT-B16 100% (169, 83.19%)
- VQA ICapt: ViT-GPT2 78.98% (219, 53.70%), BLIP-Capt-L 13.89% (52, 38.24%), BLIP2-6.7B 4.49% (24, 0%), BLIP2-2.7B 2.09% (25, 0%), TrOCR-B-P 0.55% (56, 0%)
- VQA OD: DETR-R-50 100% (129, 96.05%)
- VQA VQA: ViLT-B32-VQA 100% (86, 99.00%)
- OD OD: DETR-R-50 100% (129, 99.98%)
- OD VQA: ViLT-B32-VQA 100% (86, 99.86%)
- ICapt ICapt: ViT-GPT2 100% (219, 87.21%)
- IGen IGen: SD-1.5 100% (6367, 99.83%)

### Table 5 (Appendix D) - Percentage of model selections per task category using Name-Only model selection method
Columns: Task Type, Model, Chosen  
Data:
- VQA DocVQA: LayoutLM-DQA 100%
- VQA IClass: BEiT-B16 78.85%, DETR-R-50 21.15%
- VQA ICapt: BLIP-Capt-L 96.66%, BLIP2-6.7B 2.75%, TrOCR-B-P 0.59%
- VQA OD: DETR-R-101 95.37%, YOLOv8-S 3.02%, DETR-R-50 1.61%
- VQA VQA: ViLT-B32-VQA 100%
- OD OD: DETR-R-101 99.82%, DETR-R-50 0.18%
- OD VQA: BLIP-Capt-L 100%
- ICapt ICapt: BLIP-Capt-L 96.79%, ViT-GPT2 3.21%
- IGen IGen: SD-1.5 99.62%, OpenJourney 0.36%, SD-2.1 0.02%

### Appendix A table - Weighted performance of systems by task (sorted by Acc/J)
Columns: Task, System, Accuracy (%), Acc 95% CI (%), Energy (J), Energy 95% CI (J), Acc/J (%/J), Acc/J 95% CI  
Data:
- ICapt: CAMO-100 31.50 [28.95,34.05] 12.54 [11.94,13.14] 2.51 [2.28,2.75]; JARVIS 28.60 [26.82,30.38] 17.58 [15.15,20.01] 1.63 [1.38,1.87]; Name-Only 28.67 [26.96,30.38] 19.07 [17.18,20.96] 1.50 [1.33,1.68]; CAMO-150 31.55 [30.02,33.07] 21.68 [18.22,25.14] 1.46 [1.21,1.70]
- VQA: CAMO-150 52.54 [45.75,59.32] 7.10 [7.00,7.19] 7.40 [6.44,8.37]; CAMO-100 52.50 [45.69,59.30] 7.09 [7.00,7.19] 7.40 [6.44,8.36]; JARVIS 40.62 [33.91,47.33] 6.50 [6.46,6.54] 6.25 [5.22,7.28]; Name-Only 40.62 [33.82,47.42] 6.50 [6.46,6.54] 6.25 [5.20,7.30]
- OD: CAMO-100 70.03 [69.37,70.69] 6.59 [6.26,6.92] 10.63 [10.09,11.17]; Name-Only 71.11 [70.67,71.54] 7.15 [7.02,7.29] 9.94 [9.74,10.14]; CAMO-150 71.26 [70.84,71.68] 7.20 [7.08,7.32] 9.90 [9.73,10.07]; JARVIS 65.00 [64.65,65.35] 7.00 [6.91,7.09] 9.29 [9.15,9.42]
- IGen: CAMO-400 34.20 [33.47,34.93] 193.33 [190.87,195.79] 0.18 [0.17,0.18]; JARVIS 34.20 [33.47,34.93] 193.33 [190.89,195.77] 0.18 [0.17,0.18]; Name-Only 34.19 [33.46,34.92] 193.40 [190.96,195.84] 0.18 [0.17,0.18]; CAMO-600 35.10 [34.43,35.77] 431.64 [429.50,433.78] 0.08 [0.08,0.08]

### Appendix B table - Model Profiling for Forward Pass and Full Inference Lifecycle
Columns: Task, Model ID, Acc Metric, Acc, E_fwd, E_life, T_fwd, T_life, P_fwd, P_life, GFLOPs  
Meaning (from table header): E=Energy, P=Power, T=Time; forward pass and full lifecycle values.

ICapt (ROUGE-L):
- nlpconnect/vit-gpt2-image-captioning: 0.284, E_fwd 12.66, E_life 25.30, T_fwd 0.070, T_life 0.302, P_fwd 180.8571, P_life 83.7748, GFLOPs 20.07
- Salesforce/blip-image-captioning-base: 0.315, 12.54, 27.00, 0.090, 0.351, 139.3333, 76.9231, 64.38
- Salesforce/blip-image-captioning-large: 0.286, 17.23, 53.50, 0.100, 0.600, 172.3000, 89.1667, 202.77
- Salesforce/blip2-opt-2.7b: 0.301, 43.17, 319.20, 0.190, 3.407, 227.2105, 93.6895, 362.21
- Salesforce/blip2-opt-6.7b: 0.320, 110.84, 701.20, 0.410, 7.472, 270.3415, 93.8437, 506.37

VQA (ROUGE-L):
- dandelin/vilt-b32-finetuned-vqa: 0.4062, 6.50, 9.00, 0.0141, 0.1525, 460.9929, 59.0164, 13.79
- Salesforce/blip-vqa-base: 0.5262, 7.10, 30.40, 0.0319, 0.4465, 222.5705, 68.0851, 55.54
- Salesforce/blip-vqa-capfilt-large: 0.5262, 7.40, 30.50, 0.0416, 0.4436, 177.8846, 68.7556, 55.54
- microsoft/git-large-vqav2: 0.0561, 9.50, 35.30, 0.0461, 0.4309, 206.0738, 81.9216, 394.86
- ivelin/donut-refexp-combined-v1: 0.0406, 12.60, 31.90, 0.0774, 0.3349, 162.7907, 95.2523, 335.09
- microsoft/git-base-textvqa: 0.0565, 8.30, 14.40, 0.0343, 0.2169, 241.9825, 66.3900, 177.16
- microsoft/git-base-vqav2: 0.0727, 7.40, 14.20, 0.0325, 0.2157, 227.6923, 65.8322, 177.16
- microsoft/git-large-textvqa: 0.0527, 8.30, 34.20, 0.0396, 0.4519, 209.5960, 75.6805, 394.86
- tufa15nik/vilt-finetuned-vqasi: 0.4062, 6.60, 7.50, 0.0143, 0.1415, 461.5385, 53.0035, 13.79

OD (mAP@0.5):
- facebook/detr-resnet-101: 0.713, 7.20, 15.60, 0.0360, 0.2021, 220.1258, 76.8453, 107.53
- facebook/detr-resnet-50: 0.650, 7.00, 14.00, 0.0293, 0.1582, 280.9917, 94.2998, 60.18
- hustvl/yolos-tiny: 0.5578, 3.80, 3.80, 0.0123, 0.0532, 308.9431, 71.4286, 6.17
- hustvl/yolos-small: 0.6415, 7.70, 15.40, 0.0500, 0.1564, 154.0000, 98.4655, 56.15
- google/owlvit-base-patch32: 0.5478, 7.10, 21.60, 0.0353, 0.2852, 201.1331, 75.7363, 58.69
- ultralyticsplus/yolov8s: 0.6199, 1.20, 1.20, 0.0115, 0.0179, 104.3478, 67.0391, 14.30

IGen (CLIP):
- CompVis/stable-diffusion-v1-4: 0.338, 186.72, 495.59, 0.670, 2.5688, 278.6866, 192.9248, 339.01
- runwayml/stable-diffusion-v1-5: 0.342, 193.33, 510.51, 0.680, 2.5645, 284.3088, 199.0689, 339.01
- prompthero/openjourney: 0.331, 200.70, 511.74, 0.690, 2.5648, 290.8696, 199.5236, 339.01
- hakurei/waifu-diffusion: 0.273, 193.53, 504.37, 0.670, 2.6586, 288.8507, 189.7123, 339.51
- stabilityai/stable-diffusion-2-1: 0.351, 431.64, 928.08, 1.470, 3.7685, 293.6327, 246.2736, 339.51
- stabilityai/stable-diffusion-2: 0.348, 439.27, 938.69, 1.490, 3.8068, 294.8121, 246.5820, 339.51

---

## 5. Algorithms (data/logic provided)

### Algorithm 1 - Model Selector
- Input: Model set M = {(m, tau(m), E_avg(m), Acc(m))}; usable energy budget E_usable; task type tau; delta_t_retry
- Output: Selected model m*
- Logic:
  1. Repeat until budget-feasible model exists:
     - filter by task type
     - pull latest usable energy budget from tracker
     - filter models where E_avg(m) <= E_usable
     - if none, wait delta_t_retry
  2. Pareto filter: keep models not dominated by another on (lower energy, higher accuracy)
  3. Return argmax accuracy in Pareto set

### Algorithm 2 - Cost Budget Tracker (Appendix C)
- Input: Slot duration S, energy level C, polling interval delta_t, EWMA weight alpha
- Output: E_usable
- Logic:
  1. Initialize E_used=0, P_EWMA=0
  2. For each polling step k in slot:
     - measure E_k = energy(delta_t)
     - instantaneous power P_k = E_k/delta_t
     - EWMA update P_EWMA = alpha*P_k + (1-alpha)*P_EWMA
     - accumulate E_used
     - remaining time t_rem = S - k*delta_t
     - predicted remaining E_pred_rem = P_EWMA * t_rem
     - total predicted E_pred_tot = E_used + E_pred_rem
     - usable budget E_usable = max(0, C - E_pred_tot)

---

## 6. Experimental/Implementation Data to Reuse as Documentation Pattern

- Task taxonomy table (Table 1 style).
- Prompt-level task combination audit table (Table 2 style) - useful for showing failure modes.
- Model profile table with both forward-pass and full lifecycle (Appendix B style) - very important for cost-aware decisions.
- Selection-distribution tables showing baseline bias (Tables 4/5 style).
- Pareto/Acc-J comparison table with confidence intervals (Appendix A style).
- Architecture figure (Figure 2 style): orchestrator + selector + budget tracker.
- Budget compliance figure (Figure 5 style): cap line + realized bars over time slots.
- Overhead numbers reported explicitly (latency ms, CPU mJ, GPU W/J overhead, token counts).

## 7. Key Numbers (for quick reference)

- Tasks: 4 (ICapt, VQA, OD, IGen)
- Models hosted: 26
- Prompt subsets: VQA/OD 5000, ICapt/IGen 1000 (analysis); 100 per task (evaluation)
- VQA misclassification: 99.2% had >=2 tasks
- OD misclassification: 99.2% classified as OD+VQA
- CAMO accuracy gain: 0.90%-11.92%
- CAMO-100 Acc/J gains vs JARVIS: 54% ICapt, 14.4% OD, 18.4% VQA
- Pareto-efficient selections: CAMO 100%, JARVIS 72.3%, Name-Only 72.7%
- CAMO selection latency: 7.2 ms; JARVIS/LLM-based: 4.51 s
- CAMO decision energy: 21.9 mJ CPU; tracker 1 mJ CPU + 0.316 W GPU polling overhead
- LLM selector tokens: 2081 avg (1977 in, 104 out)

## 8. Notes for Our Project

- This paper is directly relevant to our Gap 1 (energy-aware routing/selection). It shows a strong pattern: quantitative profiling + budget + Pareto beats qualitative popularity routing.
- Our proposed J-ROUTE extends this by making the objective explicit: minimize expected end-to-end Joules per correct answer subject to calibrated quality threshold (`P(correct) >= tau`) and by including full cascade/retry/router overhead.
- Our proposed MDB-Sched is different scope (serving placement/KV-weight locality/data movement), not covered by this paper.
- Documentation pattern to copy: clear task table, profiling table, algorithm boxes, architecture figure, cap-vs-realized figure, baseline-bias table, and CI table.
