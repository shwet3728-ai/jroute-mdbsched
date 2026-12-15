#!/usr/bin/env python3
import json, hashlib, random, datetime
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
OUT=ROOT/'experiments/corpus_crosscheck/results'
OUT.mkdir(parents=True, exist_ok=True)
random.seed(42)
N=10000

# Question templates covering "every direction" (dimensions)
DIRECTIONS=[
    'gap1_routing_jroute',
    'gap2_sched_mdb',
    'measurement_validation',
    'physics_math',
    'cross_paper_patent'
]

# base question families (deterministic)
families=[
    ('math_landauer','Given T={T}K, compute E_min=k_B*T*ln(2) in joules (scientific).','physics'),
    ('math_joule','Given power P={P}W and time t={t}s, compute energy J=P*t.','measurement'),
    ('math_j_per_correct','Given J_total={J}J and p_correct={p}, compute J_per_correct=J_total/p_correct.','gap1'),
    ('jroute_constraint','For tau={tau} and p_cal={pcal}, is action feasible under p_cal>=tau? answer yes/no.','gap1'),
    ('jroute_select','Choose min-energy feasible action among A(p={p1},J={j1}), B(p={p2},J={j2}), C(p={p3},J={j3}) for tau={tau}.','gap1'),
    ('cascade_energy','Given reach probs {r1},{r2} and step energies {e1},{e2}, compute expected cascade energy.','gap1'),
    ('kv_bytes','Given L={L}, d_kv={dkv}, b={b} bytes, n_tokens={n}, compute B_KV=2*L*d_kv*b*n_tokens.','gap2'),
    ('deltaB','Given W_m={W}, cold={cold}, KV_miss={kvm}, Spill={spill}, PrefixReuse={pr}, compute deltaB.','gap2'),
    ('bytes_energy','Given bytes={B} and e_hbm={e} J/byte, compute bytes energy.','gap2'),
    ('slo_feasible','Given TTFT={ttft}, D_TTFT={dttft}, TBT={tbt}, D_TBT={dtbt}, is SLO feasible? yes/no.','gap2'),
    ('prefix_reuse','Given shared_prefix_tokens={s} and total_prefix_tokens={t}, compute prefix_reuse ratio.','gap2'),
    ('paper_match','Which corpus items mention concept "{concept}"? Return matching corpus IDs.','cross'),
    ('patent_match','Which patent IDs mention concept "{concept}"? Return matching patent IDs.','cross'),
    ('cross_compare','Compare papers vs patents for concept "{concept}": return paper_count, patent_count, ids.','cross'),
]

concepts=[
    'energy-aware routing','joules per correct answer','KV cache','prefix cache','memory locality','data movement','scheduling','batching','SLO','TTFT','quality threshold','calibration','HMB','HBM','GPU power','trace','cascade','model selection'
]

rows=[]
for i in range(1,N+1):
    fam = families[(i-1) % len(families)]
    fid, template, cat = fam
    direction = DIRECTIONS[(i-1) % len(DIRECTIONS)]
    # deterministic params from i
    T = 250 + (i % 101)            # 250..350
    P = 20 + (i % 381)             # 20..400 W
    t = 1 + (i % 120)              # 1..120 s
    J = round(0.5 + (i % 5000)/100, 3)
    p = round(0.1 + ((i % 90)/100), 3)
    tau = round(0.5 + ((i % 50)/100), 2)
    pcal = round(0.4 + ((i % 61)/100), 2)
    p1,p2,p3 = round(0.4 + ((i%60)/100),2), round(0.5 + ((i%50)/100),2), round(0.6 + ((i%40)/100),2)
    j1,j2,j3 = 1 + (i%10), 2 + (i%10), 3 + (i%12)
    r1 = round(1.0,3); r2 = round(((i%80)+10)/100,3)
    e1 = 1 + (i%15); e2 = 2 + (i%20)
    L = 8 + (i%57)
    dkv = 128 * (1 + (i%8))
    bbytes = 1 + (i%4)
    n = 64 + (i%4096)
    W = (1 + (i%8)) * 1_000_000_000
    cold = i % 2
    kvm = (i%1000) * 1024
    spill = (i%500) * 4096
    pr = (i%800) * 1024
    B = (i%1_000_000) * 1024
    e = [1e-12,5e-12,1e-11,5e-11][i%4]
    ttft = round(0.1 + (i%300)/100,2)
    dttft = round(0.5 + (i%250)/100,2)
    tbt = round(0.01 + (i%40)/100,3)
    dtbt = round(0.05 + (i%30)/100,3)
    s_tok = 128 * (i%40)
    t_tok = s_tok + 128 * (1 + (i%40))
    concept = concepts[i % len(concepts)]

    params = dict(T=T,P=P,t=t,J=J,p=p,tau=tau,pcal=pcal,p1=p1,j1=j1,p2=p2,j2=j2,p3=p3,j3=j3,r1=r1,r2=r2,e1=e1,e2=e2,L=L,dkv=dkv,b=bbytes,n=n,W=W,cold=cold,kvm=kvm,spill=spill,pr=pr,B=B,e=e,ttft=ttft,dttft=dttft,tbt=tbt,dtbt=dtbt,s=s_tok,tt=t_tok,concept=concept)
    question = template.format(**params)

    # compute expected answer (validation)
    if fid=='math_landauer':
        k_b=1.380649e-23; ans=k_b*T*0.6931471805599453
        expected=f"{ans:.6e} J"; vtype='numeric_tol'; tol=1e-30
    elif fid=='math_joule':
        ans=P*t; expected=f"{ans} J"; vtype='exact'; tol=0
    elif fid=='math_j_per_correct':
        ans=J/p if p!=0 else None; expected=f"{ans:.6f} J/correct" if ans is not None else 'undefined'; vtype='numeric_tol'; tol=1e-6
    elif fid=='jroute_constraint':
        ans = 'yes' if pcal>=tau else 'no'; expected=ans; vtype='exact'; tol=0
    elif fid=='jroute_select':
        cands=[('A',p1,j1),('B',p2,j2),('C',p3,j3)]
        feas=[c for c in cands if c[1]>=tau]
        if feas:
            best=min(feas,key=lambda x:(x[2],-x[1])); ans=best[0]
        else:
            best=max(cands,key=lambda x:(x[1],-x[2])); ans=best[0]+' (fallback)'
        expected=ans; vtype='exact'; tol=0
    elif fid=='cascade_energy':
        # simplified expected cascade energy (reach1*e1 + reach2*e2)
        ans=r1*e1 + r2*e2; expected=f"{ans:.6f} J"; vtype='numeric_tol'; tol=1e-6
    elif fid=='kv_bytes':
        ans=2*L*dkv*bbytes*n; expected=str(ans)+' bytes'; vtype='exact'; tol=0
    elif fid=='deltaB':
        ans=cold*W + kvm + spill - pr; expected=str(ans)+' bytes'; vtype='exact'; tol=0
    elif fid=='bytes_energy':
        ans=B*e; expected=f"{ans:.12e} J"; vtype='numeric_tol'; tol=1e-18
    elif fid=='slo_feasible':
        ans='yes' if (ttft<=dttft and tbt<=dtbt) else 'no'; expected=ans; vtype='exact'; tol=0
    elif fid=='prefix_reuse':
        ans=(s_tok/t_tok) if t_tok else 0; expected=f"{ans:.6f}"; vtype='numeric_tol'; tol=1e-9
    elif fid in ('paper_match','patent_match','cross_compare'):
        # corpus-dependent; validation is done by crosscheck script
        expected='COMPUTED_BY_CROSSCHECK'; vtype='corpus_lookup'; tol=None
    else:
        expected='N/A'; vtype='none'; tol=None

    rec={
        'qid': f'Q{i:05d}',
        'index': i,
        'direction': direction,
        'family': fid,
        'category': cat,
        'question': question,
        'params': params,
        'expected': expected,
        'validation_type': vtype,
        'tolerance': tol,
    }
    # add deterministic hash for validation
    h=hashlib.sha256(json.dumps(rec, sort_keys=True).encode()).hexdigest()
    rec['record_sha256']=h
    rows.append(rec)

out_path=OUT/'questions_10k.jsonl'
with open(out_path,'w') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False)+'\n')
# summary
summary={
    'generated_at':datetime.datetime.now().isoformat(),
    'count':len(rows),
    'directions':DIRECTIONS,
    'families':[f[0] for f in families],
    'file':str(out_path),
    'note':'Every question has a validation type and expected value or corpus-lookup validation.'
}
(OUT/'questions_10k_summary.json').write_text(json.dumps(summary,indent=2))
print('wrote',len(rows),'to',out_path)
