#!/usr/bin/env python3
"""MDB-Sched sensitivity v2: includes a case where min-bytes != min-energy."""
import csv,json,itertools,datetime
from pathlib import Path
ROOT=Path('/Users/shwet/Device-A/research/energy-efficient-ai')
OUT=ROOT/'results/step1'
NOW=datetime.datetime.now().isoformat(timespec='seconds')
rows=[]
model_W=2_000_000_000
# Add a placement that has fewest bytes but is very slow (runtime dominates)
states=[
 {'name':'hot_same_prefix','cold':0,'prefix_reuse':200000,'kv_miss':50000,'spill':0,'ttft':0.2,'tbt':0.02},
 {'name':'hot_same_noprefix','cold':0,'prefix_reuse':0,'kv_miss':250000,'spill':0,'ttft':0.3,'tbt':0.02},
 {'name':'remote_cache_tiny_bytes_slow','cold':0,'prefix_reuse':240000,'kv_miss':10000,'spill':0,'ttft':2.5,'tbt':0.12}, # lower bytes but violates SLO / slow
 {'name':'local_low_bytes_slow','cold':0,'prefix_reuse':220000,'kv_miss':30000,'spill':0,'ttft':1.0,'tbt':0.08}, # fewer bytes but slower
 {'name':'warm_other_prefix','cold':1,'prefix_reuse':200000,'kv_miss':50000,'spill':0,'ttft':0.8,'tbt':0.03},
 {'name':'cold_noprefix','cold':1,'prefix_reuse':0,'kv_miss':250000,'spill':0,'ttft':1.5,'tbt':0.03},
]
out_tokens=[64,256,1024]
p_static=[20,100,300]
e_hbm=[1e-12,1e-11,1e-10]
E_compute_per_tok=[0.001]
slo_ttft=2.0
slo_tbt=0.10
case=0
for ot,ps,eh,ec in itertools.product(out_tokens,p_static,e_hbm,E_compute_per_tok):
    case+=1
    cands=[]
    for s in states:
        bytes_moved=max(0,s['cold']*model_W + s['kv_miss'] + s['spill'] - s['prefix_reuse'])
        runtime=s['ttft']+ot*s['tbt']
        E = bytes_moved*eh + ps*runtime + ec*ot
        feasible = (s['ttft']<=slo_ttft and s['tbt']<=slo_tbt)
        cands.append({**s,'bytes_moved':bytes_moved,'runtime':runtime,'E_proxy':E,'feasible':feasible})
    feas=[c for c in cands if c['feasible']]
    if not feas: feas=cands
    min_bytes=min(feas,key=lambda x:(x['bytes_moved'],x['E_proxy']))
    min_energy=min(feas,key=lambda x:(x['E_proxy'],x['bytes_moved']))
    chosen=min_bytes
    baseline=next(c for c in cands if c['name']=='cold_noprefix')
    rows.append({'case':case,'out_tokens':ot,'P_static':ps,'e_hbm_j_per_byte':eh,
      'chosen':chosen['name'],'chosen_bytes':chosen['bytes_moved'],'chosen_E':round(chosen['E_proxy'],6),'chosen_runtime':round(chosen['runtime'],4),
      'min_energy':min_energy['name'],'min_energy_E':round(min_energy['E_proxy'],6),'min_energy_bytes':min_energy['bytes_moved'],'min_energy_runtime':round(min_energy['runtime'],4),
      'min_bytes_eq_min_energy':chosen['name']==min_energy['name'],
      'bytes_saved_vs_cold_pct':round((baseline['bytes_moved']-chosen['bytes_moved'])*100/baseline['bytes_moved'],4),
      'energy_saved_vs_cold_pct':round((baseline['E_proxy']-chosen['E_proxy'])*100/baseline['E_proxy'],4)})
fieldnames=list(rows[0].keys())
with open(OUT/'mdbsched_sensitivity_v2.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fieldnames); w.writeheader(); w.writerows(rows)
summary={'generated_at':NOW,'total':len(rows),
 'min_bytes_eq_min_energy':sum(1 for r in rows if r['min_bytes_eq_min_energy']),
 'min_bytes_diff_from_min_energy':sum(1 for r in rows if not r['min_bytes_eq_min_energy']),
 'divergent_examples':[r for r in rows if not r['min_bytes_eq_min_energy']][:5],
 'notes':['When a candidate has fewer bytes but much higher runtime and high static power / low e_hbm, min-energy can differ from min-bytes.',
          'Therefore MDB-Sched should use bytes as primary objective but keep SLO and runtime/static energy term in constraints/model.']}
open(OUT/'mdbsched_sensitivity_v2_summary.json','w').write(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
