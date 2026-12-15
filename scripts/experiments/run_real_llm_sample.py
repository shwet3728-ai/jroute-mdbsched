#!/usr/bin/env python3
"""Real LLM inference sample on local Ollama (M3 8GB friendly).

- Runs real model inference for a sample of questions.
- Evaluates 4 routing directions per question (always-small, always-large, heuristic-cascade, J-ROUTE)
  using real measured latency/tokens + proxy energy model.
- Evaluates 4 scheduling directions per question using proxy MDB-Sched scores.
- Saves checkpointed JSONL and summary.

Limitations: only one local model installed (qwen2.5-coder:3b). 
We use prompt modes as small/large proxies and document this.
"""
import json, time, subprocess, hashlib, os, datetime, random, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
QFILE=ROOT/'experiments/corpus_crosscheck/results/questions_10k.jsonl'
OUT=ROOT/'experiments/real_inference/ollama'
OUT.mkdir(parents=True, exist_ok=True)
LOG=OUT/'real_inference_log.jsonl'
SUMMARY=OUT/'real_inference_summary.json'

MODEL=os.environ.get('OLLAMA_MODEL','qwen2.5-coder:3b')
SAMPLE_N=int(os.environ.get('SAMPLE_N','500'))  # real LLM calls
SEED=int(os.environ.get('SEED','42'))
random.seed(SEED)

# Load questions
questions=[]
with open(QFILE) as f:
    for line in f:
        questions.append(json.loads(line))
# pick deterministic sample
idxs=list(range(len(questions)))
random.shuffle(idxs)
idxs=sorted(idxs[:SAMPLE_N])
sample=[questions[i] for i in idxs]

# Resume support
done=set()
if LOG.exists():
    for line in LOG.read_text().splitlines():
        if not line.strip(): continue
        try: done.add(json.loads(line)['qid'])
        except Exception: pass

def call_ollama(prompt, mode='small'):
    # mode affects prompt/length proxy for "small vs large" behavior
    if mode=='small':
        full = f"Answer briefly and exactly.\n{prompt}\nAnswer:"
    else:
        full = f"Answer step by step, then give final answer clearly.\n{prompt}\nAnswer:"
    t0=time.time()
    r=subprocess.run(['ollama','run',MODEL,full], capture_output=True,text=True)
    dt=time.time()-t0
    out=(r.stdout or '').strip()
    # rough token proxy
    in_tok=max(1,len(full.split()))
    out_tok=max(1,len(out.split()))
    return {
        'mode':mode,'latency_s':round(dt,4),'output':out[:1000],
        'input_tokens_proxy':in_tok,'output_tokens_proxy':out_tok,
        'returncode':r.returncode,
        'stderr_tail':(r.stderr or '')[-200:]
    }

def numeric_equal(expected, got, tol):
    try:
        # extract number
        import re
        e=re.findall(r'-?\d+\.?\d*(?:e[+-]?\d+)?', str(expected).replace(',',''))
        g=re.findall(r'-?\d+\.?\d*(?:e[+-]?\d+)?', str(got).replace(',',''))
        if not e or not g: return False
        return abs(float(e[0])-float(g[0])) <= max(tol, 1e-9*abs(float(e[0])))
    except Exception:
        return False

def validate_answer(q, output):
    v=q['validation_type']
    exp=q['expected']
    if v=='exact':
        # normalize
        out=str(output).strip().lower()
        ex=str(exp).strip().lower()
        if ex in out: return True
        # also try last token/line
        return out.split()[-1]==ex if out.split() else False
    if v=='numeric_tol':
        return numeric_equal(exp, output, q.get('tolerance') or 1e-6)
    if v=='corpus_lookup':
        # can't validate by LLM output; mark as not_directly_validated
        return None
    return None

# proxy energy model (laptop proxy; not hardware joules)
# E_proxy = P_idle_base*latency + k_token*out_tokens + k_in*in_tokens
P_IDLE_W=8.0      # proxy baseline watts
K_OUT_J_PER_TOK=0.02
K_IN_J_PER_TOK=0.005

def energy_proxy(latency_s,in_tok,out_tok):
    return P_IDLE_W*latency_s + K_OUT_J_PER_TOK*out_tok + K_IN_J_PER_TOK*in_tok

rows=[]
start=time.time()
with open(LOG,'a') as logf:
    for n,q in enumerate(sample,1):
        if q['qid'] in done:
            continue
        # real calls: small and large mode (2 real inferences per question)
        small=call_ollama(q['question'], mode='small')
        large=call_ollama(q['question'], mode='large')
        # validation
        small_ok=validate_answer(q, small['output'])
        large_ok=validate_answer(q, large['output'])
        # energies
        small_E=energy_proxy(small['latency_s'], small['input_tokens_proxy'], small['output_tokens_proxy'])
        large_E=energy_proxy(large['latency_s'], large['input_tokens_proxy'], large['output_tokens_proxy'])
        # routing directions
        # always-small
        dirs={}
        dirs['always_small']={'E_proxy_j':small_E,'correct':small_ok,'latency_s':small['latency_s']}
        dirs['always_large']={'E_proxy_j':large_E,'correct':large_ok,'latency_s':large['latency_s']}
        # heuristic cascade: try small, if not validated true then escalate
        if small_ok is True:
            dirs['heuristic_cascade']={'E_proxy_j':small_E,'correct':small_ok,'latency_s':small['latency_s'],'path':'small'}
        else:
            dirs['heuristic_cascade']={'E_proxy_j':small_E+large_E,'correct':large_ok,'latency_s':small['latency_s']+large['latency_s'],'path':'small->large'}
        # J-ROUTE (oracle-calibrated proxy using observed outcomes as p_cal proxy for demo)
        # p_cal proxy: 0.9 if mode historically correct else 0.4 (simple) - here use actual as demo
        # For decision, use cheap predicted p: small assumed 0.65, large 0.85 (proxy)
        tau=0.7
        p_small_pred=0.65; p_large_pred=0.85
        Jhat_small=small_E; Jhat_large=large_E
        candidates=[('small',p_small_pred,Jhat_small,small_ok,small['latency_s']),('large',p_large_pred,Jhat_large,large_ok,large['latency_s'])]
        feas=[c for c in candidates if c[1]>=tau]
        if feas:
            chosen=min(feas,key=lambda x:(x[2],-x[1]))
        else:
            chosen=max(candidates,key=lambda x:(x[1],-x[2]))
        dirs['jroute_proxy']={'E_proxy_j':chosen[2],'correct':chosen[3],'latency_s':chosen[4],'chosen':chosen[0],'tau':tau}

        # scheduling directions (proxy; uses question as request)
        # simulate prefix reuse based on question family hash
        prefix_group = q['family']
        prefix_tokens = {'math_landauer':128,'math_joule':64,'math_j_per_correct':128,'jroute_constraint':128,'jroute_select':256,'cascade_energy':128,'kv_bytes':128,'deltaB':192,'bytes_energy':128,'slo_feasible':128,'prefix_reuse':64,'paper_match':256,'patent_match':256,'cross_compare':320}.get(prefix_group,128)
        shared = prefix_tokens * 0.7
        sched={}
        for sname, reuse_factor, locality_penalty in [('no_locality',0.0,1.0),('kv_only',0.7,0.6),('weight_only',0.2,0.7),('mdb_unified',0.8,0.4)]:
            reuse = shared*reuse_factor
            moved = max(0, (prefix_tokens+q['params'].get('n',256))*4 - reuse*4) * locality_penalty
            # proxy energy/latency
            sched_lat = small['latency_s']*(0.8 + 0.4*locality_penalty)
            sched_E = moved*1e-9*5000 + 10*sched_lat  # proxy
            sched[sname]={'bytes_moved_proxy':round(moved,2),'latency_s_proxy':round(sched_lat,4),'E_proxy_j':round(sched_E,6),'prefix_reuse_ratio':round((reuse/(prefix_tokens+1)),6)}
        rec={
            'qid':q['qid'],'direction':q['direction'],'family':q['family'],
            'model':MODEL,'timestamp':datetime.datetime.now().isoformat(),
            'small':{k:v for k,v in small.items() if k!='stderr_tail'},
            'large':{k:v for k,v in large.items() if k!='stderr_tail'},
            'small_correct':small_ok,'large_correct':large_ok,
            'small_E_proxy_j':round(small_E,6),'large_E_proxy_j':round(large_E,6),
            'routing_directions':dirs,
            'scheduling_directions':sched,
            'validation':{'has_expected':q['validation_type']!='corpus_lookup','validation_type':q['validation_type']}
        }
        logf.write(json.dumps(rec, ensure_ascii=False)+'\n'); logf.flush()
        rows.append(rec)
        if n%25==0:
            elapsed=time.time()-start
            print(f'progress {n}/{len(sample)} elapsed_s={elapsed:.1f} last_qid={q["qid"]}')

# summary
all_rows=[]
for line in LOG.read_text().splitlines():
    if line.strip():
        try: all_rows.append(json.loads(line))
        except: pass
def agg_direction(name):
    vals=[r['routing_directions'][name] for r in all_rows if name in r.get('routing_directions',{})]
    if not vals: return {}
    correct=[v['correct'] for v in vals if v['correct'] is not None]
    return {
        'n':len(vals),
        'correct_n':sum(1 for x in correct if x is True),
        'incorrect_n':sum(1 for x in correct if x is False),
        'unknown_n':sum(1 for v in vals if v['correct'] is None),
        'accuracy_on_known': round(sum(1 for x in correct if x is True)/len(correct),4) if correct else None,
        'avg_E_proxy_j': round(sum(v['E_proxy_j'] for v in vals)/len(vals),6),
        'avg_latency_s': round(sum(v['latency_s'] for v in vals)/len(vals),6),
    }
summary={
    'generated_at':datetime.datetime.now().isoformat(),
    'model':MODEL,
    'machine':'MacBook Air M3 8GB (local, no NVIDIA/NVML)',
    'sample_n_requested':SAMPLE_N,
    'real_llm_calls':len(all_rows)*2,
    'questions_with_real_inference':len(all_rows),
    'routing_direction_summary':{k:agg_direction(k) for k in ['always_small','always_large','heuristic_cascade','jroute_proxy']},
    'limitations':[
        'Only one local model installed; small/large are prompt-mode proxies, not different models.',
        'Energy is proxy (P_idle*latency + token terms), NOT measured hardware joules.',
        'Scheduling is proxy simulation, not real KV/HBM byte counters.',
        'Sampled run, not full 10k x 4 real-model-direction matrix.',
        'External GPU server + NVML/DCGM + multiple real models needed for physical validation.'
    ],
    'full_run_command':'SAMPLE_N=10000 python3 scripts/experiments/run_real_llm_sample.py (slow on this laptop)',
}
SUMMARY.write_text(json.dumps(summary,indent=2))
print('DONE', json.dumps(summary['routing_direction_summary'], indent=2))
