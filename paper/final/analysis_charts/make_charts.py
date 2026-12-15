import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
out=Path(__file__).resolve().parents[1] / 'manuscript' / 'figures'
out.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'font.family':'serif','font.size':9,'figure.facecolor':'white','savefig.facecolor':'white','savefig.dpi':300})

# 1 bar: evidence coverage by type
labels=['Math/proxy\nsimulation','Real local\ninference','Corpus relevance\ncross-check','Hardware power/bytes\nmeasurement']
vals=[176256+768+27, 1000+40, 710000, 0]
colors=['#4C78A8','#72B7B2','#F2CF5B','#E45756']
fig,ax=plt.subplots(figsize=(6.8,3.2))
bars=ax.bar(labels,[176256+768+27, 1040, 710000, 0], color=colors, edgecolor='#444', linewidth=0.5)
ax.set_yscale('log')
ax.set_ylabel('Count (log scale)')
ax.set_title('Evidence volume by type (actual project artifacts)')
for b,v,t in zip(bars,[176256+768+27,1040,710000,0],['177,051 cases','1,040 calls','710,000 pairs','0']):
    ax.text(b.get_x()+b.get_width()/2, max(v,0.8), t, ha='center', va='bottom', fontsize=8)
ax.set_ylim(0.5, 2_000_000)
fig.tight_layout(); fig.savefig(out/'fig11_evidence_volume.png', bbox_inches='tight'); fig.savefig(out/'fig11_evidence_volume.pdf', bbox_inches='tight'); plt.close(fig)

# 2 pie: cross-check
fig,ax=plt.subplots(figsize=(4.8,3.2))
ax.pie([276726,710000-276726], labels=['Matched (relevance)\n276,726 (39.0%)','Not matched\n433,274 (61.0%)'], autopct='%1.1f%%', colors=['#72B7B2','#DDDDDD'], startangle=90, textprops={'fontsize':8})
ax.set_title('Corpus cross-check (10,000 Q x 71 items = 710,000 pairs)')
fig.tight_layout(); fig.savefig(out/'fig12_crosscheck_pie.png', bbox_inches='tight'); fig.savefig(out/'fig12_crosscheck_pie.pdf', bbox_inches='tight'); plt.close(fig)

# 3 bar: Big Pickle
labels=['always_small','always_large','heuristic_cascade','jroute_proxy']
energy=[7.316688,8.022206,14.356725,8.022206]
lat=[0.901951,0.982126,1.763216,0.982126]
acc=[0.0178,0.0051,0.0178,0.0051]
x=np.arange(len(labels))
fig,axes=plt.subplots(1,3,figsize=(8.8,3.0))
for ax,vals,title in [(axes[0],energy,'Avg proxy energy (J)'),(axes[1],lat,'Avg latency (s)'),(axes[2],acc,'accuracy_on_known')]:
    bs=ax.bar(x,vals,color=['#4C78A8','#F58518','#E45756','#B279A2'], edgecolor='#444', linewidth=0.4)
    ax.set_xticks(x); ax.set_xticklabels(['small','large','cascade','jroute'], rotation=15)
    ax.set_title(title, fontsize=9)
    for b,v in zip(bs,vals): ax.text(b.get_x()+b.get_width()/2, v, f'{v:.4g}', ha='center', va='bottom', fontsize=6.5)
axes[2].set_ylim(0,0.03)
fig.suptitle('Big Pickle real run (500Q/1000 calls, one local model, proxy energy)', fontsize=9)
fig.tight_layout(); fig.savefig(out/'fig13_bigpickle_bars.png', bbox_inches='tight'); fig.savefig(out/'fig13_bigpickle_bars.pdf', bbox_inches='tight'); plt.close(fig)

# 4 stacked bars: JROUTE
fig,ax=plt.subplots(figsize=(5.2,3.0))
names=['J-ROUTE v1','J-ROUTE v2']
feasible=[67584,77760]
fallback=[15360,15552]
ax.bar(names, feasible, label='Feasible', color='#72B7B2', edgecolor='#444')
ax.bar(names, fallback, bottom=feasible, label='Fallback (no feasible)', color='#F2CF5B', edgecolor='#444')
ax.set_ylabel('Combinations')
ax.set_title('J-ROUTE simulation outcomes (0 violations)')
for i,(f,fb) in enumerate(zip(feasible,fallback)):
    ax.text(i,f/2,f'{f:,}',ha='center',va='center',fontsize=8)
    ax.text(i,f+fb/2,f'{fb:,}',ha='center',va='center',fontsize=8)
    ax.text(i,f+fb+1500,f'Total {f+fb:,}',ha='center',fontsize=8)
ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(out/'fig14_jroute_outcomes.png', bbox_inches='tight'); fig.savefig(out/'fig14_jroute_outcomes.pdf', bbox_inches='tight'); plt.close(fig)

# 5 pie/bar for MDB
fig,ax=plt.subplots(figsize=(5.2,3.0))
cats=['Bytes saved\nvs cold','Proxy energy saved\nvs cold','Min-bytes ==\nmin-energy (grid)','Min-bytes ==\nmin-energy (sens.)']
vals=[768,768,768,27]
den=[768,768,768,27]
ax.bar(cats, [v/d*100 for v,d in zip(vals,den)], color=['#4C78A8','#72B7B2','#F2CF5B','#E45756'], edgecolor='#444')
ax.set_ylim(0,115); ax.set_ylabel('Percent (%)')
ax.set_title('MDB-Sched proxy/simulation outcomes')
for i,(v,d) in enumerate(zip(vals,den)):
    ax.text(i, 102, f'{v}/{d}', ha='center', fontsize=8)
fig.tight_layout(); fig.savefig(out/'fig15_mdbsched_outcomes.png', bbox_inches='tight'); fig.savefig(out/'fig15_mdbsched_outcomes.pdf', bbox_inches='tight'); plt.close(fig)

print('made')
