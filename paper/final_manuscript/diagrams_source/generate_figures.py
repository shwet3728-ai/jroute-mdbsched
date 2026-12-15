import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
from pathlib import Path

out = Path('/Users/shwet/Device-A/research/energy-efficient-ai/paper/final_manuscript/manuscript/figures')
out.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif', 'Liberation Serif'],
    'font.size': 9,
    'axes.titlesize': 10,
    'figure.facecolor': 'white',
    'savefig.facecolor': 'white',
    'savefig.dpi': 300,
})

def box(ax, xy, w, h, text, fc='#F5F5F5', ec='#333333', fontsize=8, ha='center', va='center'):
    x,y=xy
    rect=FancyBboxPatch((x,y), w,h, boxstyle="round,pad=0.01,rounding_size=0.02",
                        linewidth=0.8, edgecolor=ec, facecolor=fc)
    ax.add_patch(rect)
    ax.text(x+w/2, y+h/2, text, ha=ha, va=va, fontsize=fontsize, wrap=True)
    return rect

def arrow(ax, start, end, text=None, fontsize=7):
    ax.annotate('', xy=end, xytext=start,
                arrowprops=dict(arrowstyle='->', lw=0.8, color='#333333'))
    if text:
        mx,my=(start[0]+end[0])/2,(start[1]+end[1])/2
        ax.text(mx+0.01, my+0.01, text, fontsize=fontsize, ha='center')

# Fig 1 Physical foundations
fig, ax = plt.subplots(figsize=(7.2,3.2))
ax.set_xlim(0,10); ax.set_ylim(0,4); ax.axis('off')
box(ax,(0.2,2.8),2.2,0.8,'Logical operation\n(bit erasure / switching)')
box(ax,(2.8,2.8),2.0,0.8,'CMOS switching\nE_switch ~ C*V^2')
box(ax,(5.2,2.8),2.0,0.8,'Computation\n(MACs, control)')
box(ax,(7.6,2.8),2.0,0.8,'Runtime power\nP(t) over time')
box(ax,(0.2,1.4),2.2,0.8,'Memory access\n(SRAM/HBM/DRAM)')
box(ax,(2.8,1.4),2.0,0.8,'Data movement\nN_bytes_l * e_l')
box(ax,(5.2,1.4),2.0,0.8,'System overhead\n(host/runtime/idle)')
box(ax,(7.6,1.4),2.0,0.8,'Task energy\nE_task (J)')
box(ax,(2.8,0.1),4.4,0.8,'Theoretical floor (not direct LLM energy):\nE_min >= k_B*T*ln(2)', fc='#FFF8E1')
for (x1,y1),(x2,y2) in [((2.4,3.2),(2.8,3.2)),((4.8,3.2),(5.2,3.2)),((7.2,3.2),(7.6,3.2)),
                        ((2.4,1.8),(2.8,1.8)),((4.8,1.8),(5.2,1.8)),((7.2,1.8),(7.6,1.8))]:
    arrow(ax,(x1,y1),(x2,y2))
arrow(ax,(8.6,2.8),(8.6,2.2))
arrow(ax,(6.2,1.4),(6.2,0.9))
arrow(ax,(8.6,1.4),(7.2,0.7))
ax.text(5.0,3.85,'Physical/engineering foundations to system energy (conceptual)', ha='center', fontsize=9, fontweight='bold')
fig.tight_layout(); fig.savefig(out/'fig1_physical_foundations.png', bbox_inches='tight'); fig.savefig(out/'fig1_physical_foundations.pdf', bbox_inches='tight'); plt.close(fig)

# Fig 2 LLM inference execution
fig, ax = plt.subplots(figsize=(7.2,2.4))
ax.set_xlim(0,10); ax.set_ylim(0,2.5); ax.axis('off')
steps = ['Request\narrival','Tokenize/\nparse','Prefill\n(prompt)','KV cache\ncreate/update','Decode\nloop','Token\noutput','Response\ncomplete']
xs = np.linspace(0.1,8.7,7)
for i,(s,x) in enumerate(zip(steps,xs)):
    box(ax,(x,0.9),1.0,0.8,s, fc='#F2F7FF' if i not in (2,4) else '#E8F5E9')
    if i<6: arrow(ax,(x+1.0,1.3),(xs[i+1],1.3))
ax.text(5.0,2.2,'LLM inference execution flow (prefill + decode)', ha='center', fontsize=9, fontweight='bold')
ax.text(2.2,0.55,'TTFT boundary: arrival/prompt -> first generated token', fontsize=7, ha='center')
ax.text(7.0,0.55,'TBT: interval between generated tokens during decode', fontsize=7, ha='center')
fig.tight_layout(); fig.savefig(out/'fig2_llm_inference_execution.png', bbox_inches='tight'); fig.savefig(out/'fig2_llm_inference_execution.pdf', bbox_inches='tight'); plt.close(fig)

# Fig 3 J-ROUTE architecture
fig, ax = plt.subplots(figsize=(7.2,3.4))
ax.set_xlim(0,10); ax.set_ylim(0,4.2); ax.axis('off')
box(ax,(0.2,3.0),1.6,0.8,'Incoming request\nx (prompt+meta)')
box(ax,(2.2,3.0),1.6,0.8,'Candidate actions\nA(x): small/large/\ncascade/retrieval')
box(ax,(4.2,3.0),1.5,0.8,'Quality estimate\np_cal(C=1|x,a)')
box(ax,(6.1,3.0),1.5,0.8,'Energy estimate\nJ_hat(x,a)')
box(ax,(8.0,3.0),1.7,0.8,'Feasibility filter\np_cal >= t_tau')
box(ax,(4.2,1.6),1.8,0.8,'Select min-energy\nfeasible action a*')
box(ax,(6.6,1.6),1.6,0.8,'Fallback if none\n(max p_cal, then min E)')
box(ax,(2.0,1.6),1.6,0.8,'Execute selected\npath')
box(ax,(0.2,1.6),1.4,0.8,'Response +\ntelemetry')
box(ax,(0.2,0.2),3.4,0.8,'Feedback: observed latency/tokens/outcome\nused to recalibrate p_cal and J_hat (future/online)', fc='#FFF8E1')
box(ax,(4.2,0.2),3.4,0.8,'Constraint: P(C(x,a)=1|x) >= tau\nObjective: min E[J_total(x,a)|x]', fc='#F3E5F5')
for s,e in [((1.8,3.4),(2.2,3.4)),((3.8,3.4),(4.2,3.4)),((5.7,3.4),(6.1,3.4)),((7.6,3.4),(8.0,3.4)),
            ((8.85,3.0),(6.0,2.4)),((5.1,1.6),(3.6,1.8)),((4.2,2.0),(3.6,2.0)),((2.0,2.0),(1.6,2.0)),
            ((0.9,1.6),(0.9,1.0)),((1.9,0.6),(2.8,1.6))]:
    arrow(ax,s,e)
arrow(ax,(8.8,2.0),(8.2,2.0), text='none feasible')
ax.text(5.0,4.0,'J-ROUTE: quality-constrained energy-aware routing', ha='center', fontsize=9, fontweight='bold')
fig.tight_layout(); fig.savefig(out/'fig3_jroute_architecture.png', bbox_inches='tight'); fig.savefig(out/'fig3_jroute_architecture.pdf', bbox_inches='tight'); plt.close(fig)

# Fig 4 memory hierarchy and movement
fig, ax = plt.subplots(figsize=(7.2,3.0))
ax.set_xlim(0,10); ax.set_ylim(0,3.6); ax.axis('off')
levels = [('Registers/\nSRAM',0.3,'lowest latency'),('GPU on-chip/cache',2.1,''),('GPU HBM/\nVRAM',3.9,''),('Host DRAM',5.7,''),('SSD/remote\nstorage',7.5,'highest latency')]
for i,(name,x,_) in enumerate(levels):
    h=0.55
    y=2.6-i*0.1
    box(ax,(x,y),1.4,0.7,name, fc=['#E8F5E9','#EDF7ED','#FFFDE7','#FFF3E0','#FBE9E7'][i])
ax.text(5.0,3.45,'Memory hierarchy (illustrative; not every system uses all levels)', ha='center', fontsize=9, fontweight='bold')
ax.annotate('lower distance / higher bandwidth\n(lower movement cost)', xy=(1.0,2.2), xytext=(0.3,1.3), arrowprops=dict(arrowstyle='->', lw=0.8))
ax.annotate('higher distance / lower bandwidth\n(higher movement cost)', xy=(8.8,2.0), xytext=(6.2,1.3), arrowprops=dict(arrowstyle='->', lw=0.8))
box(ax,(0.3,0.2),9.0,0.8,'Moved data in LLM serving: model weights, KV cache (K/V), activations, KV swap/spill blocks.\nMDB-Sched proxy objective: minimize high-cost bytes moved under TTFT/TBT constraints.', fc='#F5F5F5')
fig.tight_layout(); fig.savefig(out/'fig4_memory_hierarchy.png', bbox_inches='tight'); fig.savefig(out/'fig4_memory_hierarchy.pdf', bbox_inches='tight'); plt.close(fig)

# Fig 5 MDB-Sched workflow
fig, ax = plt.subplots(figsize=(7.2,3.4))
ax.set_xlim(0,10); ax.set_ylim(0,4.2); ax.axis('off')
boxes=[
    ((0.2,3.0),1.5,0.8,'Request queue\n+ metadata','#F5F5F5'),
    ((2.0,3.0),1.6,0.8,'Estimate memory\nfootprint (KV/weights)','#F5F5F5'),
    ((3.9,3.0),1.6,0.8,'Check locality\n(prefix/model/KV)','#F5F5F5'),
    ((5.8,3.0),1.7,0.8,'Compute deltaB(r,g)\nfor feasible placements','#F5F5F5'),
    ((7.8,3.0),1.9,0.8,'SLO filter\nTTFT/TBT feasible?','#F5F5F5'),
    ((5.8,1.6),1.8,0.8,'Select min-bytes\nfeasible placement','#F5F5F5'),
    ((3.4,1.6),1.8,0.8,'Execute + move data\n(weights/KV/activations)','#F5F5F5'),
    ((1.0,1.6),1.8,0.8,'Measure/log\nTTFT,TBT,bytes proxy','#F5F5F5'),
    ((0.2,0.2),4.2,0.8,'Output: schedule/order + placement decision\nFallback: least-violating or deferred action','#FFF8E1'),
    ((4.8,0.2),4.9,0.8,'Objective: min E[BytesMoved_hi_cost(pi)]  s.t. TTFT<=D_TTFT, TBT<=D_TBT','#F3E5F5'),
]
for (xy,w,h,t,fc) in boxes:
    box(ax,xy,w,h,t, fc=fc)
for s,e in [((1.7,3.4),(2.0,3.4)),((3.6,3.4),(3.9,3.4)),((5.5,3.4),(5.8,3.4)),((7.5,3.4),(7.8,3.4)),
            ((8.7,3.0),(6.7,2.4)),((5.8,2.0),(5.2,2.0)),((3.4,2.0),(2.8,2.0)),((1.9,1.6),(1.9,1.0))]:
    arrow(ax,s,e)
ax.text(5.0,4.0,'MDB-Sched: memory-distance-first scheduling workflow', ha='center', fontsize=9, fontweight='bold')
fig.tight_layout(); fig.savefig(out/'fig5_mdbsched_workflow.png', bbox_inches='tight'); fig.savefig(out/'fig5_mdbsched_workflow.pdf', bbox_inches='tight'); plt.close(fig)

# Fig 6 combined architecture
fig, ax = plt.subplots(figsize=(7.2,3.6))
ax.set_xlim(0,10); ax.set_ylim(0,4.4); ax.axis('off')
box(ax,(0.2,3.3),1.8,0.8,'Request + context\nx')
box(ax,(2.3,3.3),2.2,0.9,'J-ROUTE (routing)\nselect action a\nquality-constrained min energy', fc='#E3F2FD')
box(ax,(4.9,3.3),2.2,0.9,'MDB-Sched (scheduling)\nselect placement/order pi\nmin high-cost bytes', fc='#E8F5E9')
box(ax,(7.5,3.3),2.2,0.8,'Execution\n(model/runtime)')
box(ax,(2.3,1.8),2.2,0.8,'Quality/energy estimates\np_cal, J_hat')
box(ax,(4.9,1.8),2.2,0.8,'Memory/SLO state\nKV, weights, TTFT/TBT')
box(ax,(7.5,1.8),2.2,0.8,'Telemetry\nlatency, tokens, outcome')
box(ax,(2.3,0.3),7.4,0.9,'Feedback loop (proposed): telemetry updates routing/scheduling estimates.\nCurrent project evidence: simulation + proxy local runs; no end-to-end deployed joint runtime.', fc='#FFF8E1')
for s,e in [((2.0,3.7),(2.3,3.7)),((4.5,3.75),(4.9,3.75)),((7.1,3.75),(7.5,3.75)),
            ((3.4,3.3),(3.4,2.6)),((6.0,3.3),(6.0,2.6)),((8.6,3.3),(8.6,2.6)),((8.6,1.8),(8.6,1.2)),((4.5,1.0),(4.5,1.8)),((3.4,1.0),(3.4,1.8))]:
    arrow(ax,s,e)
ax.text(5.0,4.25,'Combined architecture: J-ROUTE + MDB-Sched', ha='center', fontsize=9, fontweight='bold')
fig.tight_layout(); fig.savefig(out/'fig6_combined_architecture.png', bbox_inches='tight'); fig.savefig(out/'fig6_combined_architecture.pdf', bbox_inches='tight'); plt.close(fig)

# Fig 7 math optimization pipeline
fig, ax = plt.subplots(figsize=(7.2,2.8))
ax.set_xlim(0,10); ax.set_ylim(0,3.2); ax.axis('off')
items=['Request state\nx','Feasible actions\nA(x), G(x)','Quality/energy/memory\nestimates','Constrained optimization\nJ-ROUTE + MDB-Sched','Selected path +\nschedule (a*, pi*)','Execution &\ntelemetry']
xs=np.linspace(0.1,8.5,6)
for x,t in zip(xs,items):
    box(ax,(x,1.2),1.3,1.0,t, fc='#F7F7F7')
    if x<8.0: arrow(ax,(x+1.3,1.7),(x+1.68,1.7))
ax.text(5.0,2.8,'Mathematical optimization pipeline (conceptual)', ha='center', fontsize=9, fontweight='bold')
ax.text(5.0,0.5,'Constraints: p_cal(C=1|x,a)>=t_tau, TTFT<=D_TTFT, TBT<=D_TBT, memory capacity', ha='center', fontsize=8)
fig.tight_layout(); fig.savefig(out/'fig7_math_pipeline.png', bbox_inches='tight'); fig.savefig(out/'fig7_math_pipeline.pdf', bbox_inches='tight'); plt.close(fig)

# Fig 8 experimental validation workflow
fig, ax = plt.subplots(figsize=(7.2,3.0))
ax.set_xlim(0,10); ax.set_ylim(0,3.5); ax.axis('off')
flow=['Source artifacts\n(logs/scripts)','Math/PnC\nsimulation','10k questions +\n71 corpus items','Cross-check\n(relevance match)','Real local runs\n(Ollama/BigPickle)','Proxy metrics +\naggregation','Evidence audit\n& reporting']
xs=np.linspace(0.1,8.5,7)
for i,(x,t) in enumerate(zip(xs,flow)):
    box(ax,(x,1.6),1.15,1.0,t, fc='#F2F7FF')
    if i<6: arrow(ax,(x+1.15,2.1),(xs[i+1],2.1))
ax.text(5.0,3.2,'Experimental validation workflow (actual project evidence)', ha='center', fontsize=9, fontweight='bold')
box(ax,(0.5,0.2),9.0,0.8,'Measured: local wall-clock latency by script timers. Proxy: energy/token counts. Simulated: J-ROUTE/MDB-Sched sweeps. Not measured: NVML/DCGM joules, HBM/KV bytes.', fc='#FFF8E1')
fig.tight_layout(); fig.savefig(out/'fig8_validation_workflow.png', bbox_inches='tight'); fig.savefig(out/'fig8_validation_workflow.pdf', bbox_inches='tight'); plt.close(fig)

# Fig 9 Big Pickle comparison (separate axes)
labels=['always_small','always_large','heuristic_cascade','jroute_proxy']
acc=[0.0178,0.0051,0.0178,0.0051]
energy=[7.316688,8.022206,14.356725,8.022206]
lat=[0.901951,0.982126,1.763216,0.982126]
x=np.arange(len(labels))
fig, axes = plt.subplots(1,3, figsize=(9.0,3.0))
for ax,vals,title,ylabel in [(axes[0],energy,'Average E_proxy (J)','Joules (proxy)'),(axes[1],lat,'Average latency (s)','Seconds'),(axes[2],acc,'accuracy_on_known','Fraction (known rows)')]:
    bars=ax.bar(x, vals, color=['#8FB3D9','#D9A38F','#D9C38F','#B8A0D9'], edgecolor='#444444', linewidth=0.5)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.set_xticks(x)
    ax.set_xticklabels(['small','large','cascade','jroute'], rotation=15)
    for b,v in zip(bars,vals):
        ax.text(b.get_x()+b.get_width()/2, v, f'{v:.4g}', ha='center', va='bottom', fontsize=7)
axes[2].set_ylim(0, max(acc)*1.4)
fig.suptitle('Big Pickle real-inference comparison (n=500 per strategy; proxy energy; one local model)', fontsize=9, fontweight='bold')
fig.tight_layout(); fig.savefig(out/'fig9_bigpickle_comparison.png', bbox_inches='tight'); fig.savefig(out/'fig9_bigpickle_comparison.pdf', bbox_inches='tight'); plt.close(fig)

# Fig 10 validation coverage
fig, ax = plt.subplots(figsize=(7.2,3.0))
names=['J-ROUTE v1','J-ROUTE v2','MDB-Sched grid','MDB-Sched sens v2','MDB-Sched reported set']
evaluated=[82944,93312,768,27,768]
unresolved=[0,0,0,0,27]
x=np.arange(len(names))
ax.bar(x, evaluated, label='Evaluated/reported cases', color='#8FB3D9', edgecolor='#444')
ax.bar(x, unresolved, bottom=evaluated, label='Unresolved in 795-case framing', color='#E07A5F', edgecolor='#444')
ax.set_xticks(x); ax.set_xticklabels(names, rotation=15, ha='right')
ax.set_ylabel('Case/combination count')
ax.set_title('Validation coverage (simulation/proxy evidence)')
ax.legend(fontsize=7)
for i,(e,u) in enumerate(zip(evaluated,unresolved)):
    ax.text(i, (e+u)*1.01, f'{e+u}', ha='center', fontsize=7)
fig.tight_layout(); fig.savefig(out/'fig10_validation_coverage.png', bbox_inches='tight'); fig.savefig(out/'fig10_validation_coverage.pdf', bbox_inches='tight'); plt.close(fig)

print('figures generated', len(list(out.glob('fig*.png'))))
