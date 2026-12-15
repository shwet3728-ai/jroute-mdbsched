#!/usr/bin/env python3
"""Step 1 v2: broader PnC/sensitivity math simulation.
Fixes v1 limitation by exploring parameter regimes where cascades and
non-hot placements can be optimal, and where min-bytes != min-energy.
"""
from __future__ import annotations
import csv, json, itertools, datetime
from pathlib import Path
ROOT = Path('/Users/shwet/Device-A/research/energy-efficient-ai')
OUT = ROOT / 'results/step1'
OUT.mkdir(parents=True, exist_ok=True)
NOW = datetime.datetime.now().isoformat(timespec='seconds')

def write_csv(path, rows, fieldnames):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fieldnames); w.writeheader(); w.writerows(rows)

def pct(n,d): return 0.0 if d==0 else 100.0*n/d

# J-ROUTE v2: include regimes where small is often good enough (cascade wins)
small_ps=[0.5,0.7,0.85,0.95]
small_Es=[0.5,1.0,2.0]
med_ps=[0.7,0.85,0.95]
med_Es=[2.0,4.0]
large_ps=[0.9,0.97,0.99]
large_Es=[6.0,10.0,16.0]
taus=[0.7,0.8,0.9,0.95]
t_tau_margins=[0.0,0.05]
verify_overheads=[0.0,0.1,0.5]  # high verify overhead makes cascade costly
accept_ths=[0.5,0.8,0.95]
router_overheads=[0.01,0.1]

rows=[]
combo=0
for p_s,e_s,p_m,e_m,p_l,e_l,tau,margin,vj,ath,rj in itertools.product(
    small_ps,small_Es,med_ps,med_Es,large_ps,large_Es,taus,t_tau_margins,verify_overheads,accept_ths,router_overheads):
    combo+=1
    t_tau=min(1.0,tau+margin)
    mcfg={'small':(p_s,e_s),'medium':(p_m,e_m),'large':(p_l,e_l)}
    actions=[]
    for name,(p,e) in mcfg.items():
        actions.append({'action':name,'type':'single','E':rj+e,'P':p})
    names=['small','medium','large']
    for rlen in [2,3]:
        for perm in itertools.permutations(names,rlen):
            reach=1.0; expE=rj; p_succ=0.0
            for i,nm in enumerate(perm):
                p,e=mcfg[nm]
                expE += reach*(e + (vj if i<len(perm)-1 else 0.0))
                accept = p>=ath
                if accept:
                    p_succ += reach*p
                    reach = 0.0 # simplified stop-on-accept
                else:
                    # escalate without counting this as success
                    reach = reach*(1.0-p) if False else reach # keep reach but no success; but need to avoid double
                    # better: not accepted means no answer returned; escalate
                    pass
            # recompute with clearer semantics:
            reach=1.0; expE=rj; p_succ=0.0
            for i,nm in enumerate(perm):
                p,e=mcfg[nm]
                expE += reach*(e + (vj if i<len(perm)-1 else 0.0))
                accepted = p>=ath
                if accepted:
                    p_succ += reach*p
                    reach = reach*(1-p) # wrong but accepted in this proxy? no.
            # clearer cascade model:
            # step i runs if reached. It produces correct with prob p_i.
            # an acceptance gate passes with prob q_i (proxy: q_i=1 if p_i>=ath else 0).
            # if passed and correct -> success stop. if passed and wrong -> bad stop (counted fail). if not passed -> escalate.
            reach=1.0; expE=rj; p_succ=0.0; p_fail_accept=0.0
            for i,nm in enumerate(perm):
                p,e=mcfg[nm]
                expE += reach*(e + (vj if i<len(perm)-1 else 0.0))
                q = 1.0 if p>=ath else 0.0
                p_succ += reach * q * p
                p_fail_accept += reach * q * (1-p)
                reach = reach * (1-q) # escalate only when not accepted
            # if ended without acceptance, last model output used as-is
            if reach>0:
                p_last,e_last=mcfg[perm[-1]]
                p_succ += reach*p_last
                # cost already counted for last step; no extra
                reach=0.0
            actions.append({'action':'cascade:' + '>'.join(perm),'type':f'cascade_{rlen}','E':expE,'P':p_succ})
    feasible=[a for a in actions if a['P']>=t_tau-1e-9]
    if feasible:
        chosen=min(feasible,key=lambda x:(x['E'],-x['P'])); decision='feasible'
    else:
        chosen=max(actions,key=lambda x:(x['P'],-x['E'])); decision='fallback'
    large=[a for a in actions if a['action']=='large'][0]
    ok = (0<=chosen['P']<=1 and chosen['E']>=0 and (decision!='feasible' or chosen['P']>=t_tau-1e-9))
    rows.append({'combo_id':combo,'p_s':p_s,'e_s':e_s,'p_m':p_m,'e_m':e_m,'p_l':p_l,'e_l':e_l,'tau':tau,'t_tau':t_tau,'vj':vj,'ath':ath,'rj':rj,
                 'decision':decision,'chosen':chosen['action'],'chosen_type':chosen['type'],'chosen_E':round(chosen['E'],6),'chosen_P':round(chosen['P'],6),
                 'large_E':round(large['E'],6),'large_P':round(large['P'],6),'E_saved_vs_large':round(large['E']-chosen['E'],6),
                 'P_delta_vs_large':round(chosen['P']-large['P'],6),'num_feasible':len(feasible),'ok':ok})

fieldnames=list(rows[0].keys())
write_csv(OUT/'jroute_math_simulation_v2.csv', rows, fieldnames)
# summary
from collections import Counter
feas=[r for r in rows if r['decision']=='feasible']
summary={'generated_at':NOW,'what':'J-ROUTE math PnC v2 (clearer cascade semantics, broader regime)',
 'total':len(rows),'feasible':len(feas),'fallback':len(rows)-len(feas),'violations':sum(1 for r in rows if not r['ok']),
 'chosen_type_counts':dict(Counter(r['chosen_type'] for r in rows)),
 'feasible_chosen_type_counts':dict(Counter(r['chosen_type'] for r in feas)),
 'feasible_saved_energy_vs_large':sum(1 for r in feas if r['E_saved_vs_large']>1e-9),
 'feasible_quality_ge_large':sum(1 for r in feas if r['P_delta_vs_large']>=-1e-9),
 'notes':['Cascade semantics: accept gate q=1 if p>=ath else 0; escalate only when not accepted; if no acceptance, last output used.',
          'Includes regimes where small model is cheap+good enough so cascades/small can beat always-large.']}
open(OUT/'jroute_math_simulation_v2_summary.json','w').write(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
