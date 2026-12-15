import json, math, os
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parents[2]
out=root/'paper/final/diagrams'
out.mkdir(parents=True, exist_ok=True)
src=root/'paper/final/diagrams_source'
src.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    'font.family':'DejaVu Sans', 'font.size':8, 'axes.titlesize':9,
    'axes.labelsize':8, 'legend.fontsize':7, 'xtick.labelsize':7, 'ytick.labelsize':7,
    'figure.dpi':200, 'savefig.dpi':300, 'axes.spines.top':False, 'axes.spines.right':False
})

# Fig A: J-ROUTE v2 simulation outcomes (from summary + csv)
summary=json.load(open(root/'experiments/simulation/results/jroute_math_simulation_v2_summary.json'))
counts={
 'Total combos': summary['total'],
 'Feasible': summary['feasible'],
 'Fallback': summary['fallback'],
 'Violations': summary['violations'],
 'Feasible saved\nenergy vs large': summary['feasible_saved_energy_vs_large'],
 'Feasible quality\n>= large': summary['feasible_quality_ge_large'],
}
fig,ax=plt.subplots(figsize=(6.5,3.2))
bars=ax.bar(list(counts.keys()), list(counts.values()), color=['#4C78A8','#72B7B2','#F58518','#E45756','#54A24B','#B279A2'])
ax.set_ylabel('Count (simulated parameter combinations)')
ax.set_title('J-ROUTE v2 simulation outcomes (simulation; no physical energy)')
ax.tick_params(axis='x', rotation=15)
for b,v in zip(bars, counts.values()):
    ax.text(b.get_x()+b.get_width()/2, v, f'{v:,}', ha='center', va='bottom', fontsize=6)
ax.set_ylim(0, max(counts.values())*1.18)
fig.tight_layout()
fig.savefig(out/'fig16_jroute_v2_outcomes.png', bbox_inches='tight')
fig.savefig(out/'fig16_jroute_v2_outcomes.pdf', bbox_inches='tight')
plt.close(fig)

# Fig B: MDB-Sched bytes/energy savings distribution (768 cases)
mdb=pd.read_csv(root/'experiments/simulation/results/mdbsched_math_simulation.csv')
fig,axes=plt.subplots(1,2, figsize=(6.8,3.0))
axes[0].hist(mdb['bytes_saved_vs_cold_pct'].dropna(), bins=20, color='#4C78A8', edgecolor='white')
axes[0].set_xlabel('Bytes saved vs cold baseline (%)')
axes[0].set_ylabel('Cases (n=768)')
axes[0].set_title('(a) Proxy bytes saved')
axes[0].axvline(mdb['bytes_saved_vs_cold_pct'].mean(), color='#E45756', linestyle='--', linewidth=1, label=f"mean={mdb['bytes_saved_vs_cold_pct'].mean():.1f}%")
axes[0].legend(frameon=False)
axes[1].hist(mdb['energy_saved_vs_cold_pct'].dropna(), bins=20, color='#72B7B2', edgecolor='white')
axes[1].set_xlabel('Proxy energy saved vs cold baseline (%)')
axes[1].set_ylabel('Cases (n=768)')
axes[1].set_title('(b) Proxy energy saved')
axes[1].axvline(mdb['energy_saved_vs_cold_pct'].mean(), color='#E45756', linestyle='--', linewidth=1, label=f"mean={mdb['energy_saved_vs_cold_pct'].mean():.1f}%")
axes[1].legend(frameon=False)
fig.suptitle('MDB-Sched simulation savings distribution (proxy; no measured bytes/joules)', fontsize=9)
fig.tight_layout()
fig.savefig(out/'fig17_mdbsched_savings_distribution.png', bbox_inches='tight')
fig.savefig(out/'fig17_mdbsched_savings_distribution.pdf', bbox_inches='tight')
plt.close(fig)

# Fig C: real inference proxy comparison (Ollama and Big Pickle)
runs=[]
for name,p in [('Ollama 20Q\n(qwen2.5-coder:3b)', root/'experiments/real_inference/ollama/real_inference_summary.json'),
               ('Big Pickle 500Q\n(opencode/big-pickle)', root/'experiments/real_inference/bigpickle/real_inference_summary.json')]:
    d=json.load(open(p))
    for pol,vals in d['routing_direction_summary'].items():
        runs.append({'run':name,'policy':pol,'avg_E_proxy_j':vals['avg_E_proxy_j'],'avg_latency_s':vals['avg_latency_s'],'accuracy_on_known':vals['accuracy_on_known']*100})
rdf=pd.DataFrame(runs)
pol_order=['always_small','heuristic_cascade','jroute_proxy','always_large']
labels={'always_small':'Always-small','heuristic_cascade':'Heuristic cascade','jroute_proxy':'J-ROUTE proxy','always_large':'Always-large'}
fig,axes=plt.subplots(1,3, figsize=(7.2,3.1))
run_names=list(rdf['run'].unique())
x=np.arange(len(pol_order)); w=0.35
colors=['#4C78A8','#F58518']
for metric, ax, title, ylabel in [
    ('avg_E_proxy_j',axes[0],'(a) Avg proxy energy','Proxy energy (J, proxy)'),
    ('avg_latency_s',axes[1],'(b) Avg latency','Latency (seconds)'),
    ('accuracy_on_known',axes[2],'(c) Accuracy on known','Accuracy (%)')
]:
    for i,run in enumerate(run_names):
        vals=[rdf[(rdf.run==run)&(rdf.policy==p)][metric].iloc[0] for p in pol_order]
        ax.bar(x+i*w, vals, width=w, label=run if metric=='avg_E_proxy_j' else None, color=colors[i])
    ax.set_xticks(x+w/2)
    ax.set_xticklabels([labels[p] for p in pol_order], rotation=20, ha='right')
    ax.set_title(title)
    ax.set_ylabel(ylabel)
axes[0].legend(frameon=False, fontsize=5.5, loc='upper left')
fig.suptitle('Real local inference proxy comparison (one model; prompt-mode small/large; not physical energy)', fontsize=8.5)
fig.tight_layout()
fig.savefig(out/'fig18_real_inference_proxy_comparison.png', bbox_inches='tight')
fig.savefig(out/'fig18_real_inference_proxy_comparison.pdf', bbox_inches='tight')
plt.close(fig)

# Fig D: MDB sensitivity v2 - bytes vs energy saved by case (proxy)
sens=pd.read_csv(root/'experiments/simulation/results/mdbsched_sensitivity_v2.csv')
fig,ax=plt.subplots(figsize=(6.8,3.0))
x=np.arange(len(sens))
ax.plot(x, sens['bytes_saved_vs_cold_pct'], marker='o', linewidth=1, markersize=3, label='Bytes saved vs cold (%)')
ax.plot(x, sens['energy_saved_vs_cold_pct'], marker='s', linewidth=1, markersize=3, label='Proxy energy saved vs cold (%)')
ax.set_xlabel('Sensitivity case index (27 cases)')
ax.set_ylabel('Savings vs cold baseline (%)')
ax.set_title('MDB-Sched v2 sensitivity (proxy; no measured bytes/joules)')
ax.set_xticks(x)
ax.set_xticklabels(sens['case'], rotation=45, ha='right', fontsize=5)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(out/'fig19_mdbsched_sensitivity_v2.png', bbox_inches='tight')
fig.savefig(out/'fig19_mdbsched_sensitivity_v2.pdf', bbox_inches='tight')
plt.close(fig)

# Manifest
manifest={
 'generated_at_utc': __import__('datetime').datetime.utcnow().isoformat()+'Z',
 'script':'paper/final/diagrams_source/generate_experiment_figures.py',
 'notes':'All figures generated only from existing repository result files. No synthetic experimental data was invented.',
 'figures':[
  {'figure':'fig16_jroute_v2_outcomes','source':'experiments/simulation/results/jroute_math_simulation_v2_summary.json','type':'bar chart','status':'simulation'},
  {'figure':'fig17_mdbsched_savings_distribution','source':'experiments/simulation/results/mdbsched_math_simulation.csv','type':'histogram panels','status':'proxy simulation'},
  {'figure':'fig18_real_inference_proxy_comparison','source':'experiments/real_inference/ollama/real_inference_summary.json; experiments/real_inference/bigpickle/real_inference_summary.json','type':'grouped bar panels','status':'real local inference proxy (one model per run, prompt-mode small/large)'},
  {'figure':'fig19_mdbsched_sensitivity_v2','source':'experiments/simulation/results/mdbsched_sensitivity_v2.csv','type':'line chart','status':'proxy simulation'}
 ]
}
open(src/'experiment_figures_manifest.json','w').write(json.dumps(manifest,indent=2))
print('ok')
