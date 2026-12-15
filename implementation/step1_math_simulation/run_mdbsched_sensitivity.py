#!/usr/bin/env python3
"""MDB-Sched sensitivity: show cases where min-bytes and min-energy diverge."""
import csv,json,itertools,datetime
from pathlib import Path
ROOT=Path('/Users/shwet/Device-A/research/energy-efficient-ai')
OUT=ROOT/'results/step1'
NOW=datetime.datetime.now().isoformat(timespec='seconds')
rows=[]
# Force a case: hot+prefix has slightly more bytes than warm no-prefix? construct manually
# but also include realistic grid
model_W=2_000_000_000
# states with explicit bytes/latency tradeoffs
states=[
 {'name':'hot_same_prefix','cold':0,'prefix_reuse':200000,'kv_miss':50000,'spill':0,'ttft':0.2,'tbt':0.02},
 {'name':'hot_same_noprefix','cold':0,'prefix_reuse':0,'kv_miss':250000,'spill':0,'ttft':0.3,'tbt':0.02},
 {'name':'warm_other_prefix','cold':1,'prefix_reuse':200000,'kv_miss':50000,'spill':0,'ttft':0.8,'tbt':0.03},
 {'name':'cold_noprefix','cold':1,'prefix_reuse':0,'kv_miss':250000,'spill':0,'ttft':1.5,'tbt':0.03},
 {'name':'hot_pressure_partial','cold':0,'prefix_reuse':100000,'kv_miss':150000,'spill':50000000,'ttft':0.4,'tbt':0.05},
 # interesting case: local has low bytes but high runtime due to contention
 {'name':'local_low_bytes_slow','cold':0,'prefix_reuse':220000,'kv_miss':30000,'spill':0,'ttft':1.0,'tbt':0.08},
]
out_tokens=[64,256,1024]
p_static=[20,100,300]
e_hbm=[1e-12,1e-11,1e-10] # when e_hbm small, runtime dominates; when large bytes dominate
E_compute_per_tok=[0.001,0.01]
slo_ttft=[2.0]
slo_tbt=[0.10]
case=0
for ot,ps,eh,ec in itertools.product(out_tokens,p_static,e_hbm,E_compute_per_tok):
    case+=1
    cands=[]
    for s in states:
        bytes_moved=max(0,s['cold']*model_W + s['kv_miss'] + s['spill'] - s['prefix_reuse'])
        runtime=s['ttft']+ot*s['tbt']
        E = bytes_moved*eh + ps*runtime + ec*ot
        feasible = (s['ttft']<=slo_ttft[0] and s['tbt']<=slo_tbt[0])
        cands.append({**s,'bytes_moved':bytes_moved,'runtime':runtime,'E_proxy':E,'feasible':feasible})
    feas=[c for c in cands if c['feasible']]
    min_bytes=min(feas,key=lambda x:(x['bytes_moved'],x['E_proxy']))
    min_energy=min(feas,key=lambda x:(x['E_proxy'],x['bytes_moved']))
    chosen=min_bytes # MDB-Sched policy
    baseline=next(c for c in cands if c['name']=='cold_noprefix')
    rows.append({'case':case,'out_tokens':ot,'P_static':ps,'e_hbm_j_per_byte':eh,'E_compute_per_tok':ec,
      'chosen_policy':'min_bytes','chosen':chosen['name'],'chosen_bytes':chosen['bytes_moved'],'chosen_E':round(chosen['E_proxy'],6),'chosen_runtime':round(chosen['runtime'],4),
      'min_energy_placement':min_energy['name'],'min_energy_E':round(min_energy['E_proxy'],6),'min_energy_bytes':min_energy['bytes_moved'],
      'min_bytes_eq_min_energy':chosen['name']==min_energy['name'],
      'baseline_cold_bytes':baseline['bytes_moved'],'baseline_cold_E':round(baseline['E_proxy'],6),
      'bytes_saved_pct':round((baseline['bytes_moved']-chosen['bytes_moved'])*100/baseline['bytes_moved'],4),
      'energy_saved_pct':round((baseline['E_proxy']-chosen['E_proxy'])*100/baseline['E_proxy'],4),
      'decision_safe':'ok'})

fieldnames=list(rows[0].keys())
with open(OUT/'mdbsched_sensitivity.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fieldnames); w.writeheader(); w.writerows(rows)
summary={'generated_at':NOW,'total':len(rows),
 'min_bytes_eq_min_energy':sum(1 for r in rows if r['min_bytes_eq_min_energy']),
 'min_bytes_diff_from_min_energy':sum(1 for r in rows if not r['min_bytes_eq_min_energy']),
 'all_bytes_saved_vs_cold':all(r['bytes_saved_pct']>0 for r in rows),
 'all_energy_saved_vs_cold':all(r['energy_saved_pct']>0 for r in rows),
 'notes':['Shows tradeoff regime: when e_hbm is very small and static power/runtime dominate, min-bytes may differ from min-energy.',
          'This justifies keeping SLO/runtime/static term in model and not claiming bytes-only always equals min joules.']}
open(OUT/'mdbsched_sensitivity_summary.json','w').write(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
