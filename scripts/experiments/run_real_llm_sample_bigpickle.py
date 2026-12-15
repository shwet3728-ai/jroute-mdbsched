#!/usr/bin/env python3
"""Real LLM inference sample using OpenCode Big Pickle only.

- Uses: opencode run --model opencode/big-pickle
- No ollama/qwen.
- 2 real calls per question (small/large prompt modes) => 1000 calls for 500 sample.
- Evaluates 4 routing directions + 4 scheduling proxy directions per question.
- Checkpointed JSONL.
"""
import json, time, subprocess, os, datetime, random, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
QFILE=ROOT/'experiments/corpus_crosscheck/results/questions_10k.jsonl'
OUT=ROOT/'experiments/real_inference/bigpickle'
OUT.mkdir(parents=True, exist_ok=True)
LOG=OUT/'real_inference_log.jsonl'
SUMMARY=OUT/'real_inference_summary.json'

MODEL=os.environ.get('OPENCODE_MODEL','opencode/big-pickle')
SAMPLE_N=int(os.environ.get('SAMPLE_N','500'))
SEED=int(os.environ.get('SEED','42'))
random.seed(SEED)

questions=[]
with open(QFILE) as f:
    for line in f:
        questions.append(json.loads(line))
idxs=list(range(len(questions)))
random.shuffle(idxs)
idxs=sorted(idxs[:SAMPLE_N])
sample=[questions[i] for i in idxs]

# Resume
done=set()
if LOG.exists():
    for line in LOG.read_text().splitlines():
        if not line.strip(): continue
        try: done.add(json.loads(line)['qid'])
        except Exception: pass

def parse_opencode_output(text):
    # remove ANSI codes
    ansi = re.compile(r'\x1B\[[0-?]*[ -/]*[@-~]')
    t = ansi.sub('', text or '')
    lines = [l.rstrip() for l in t.splitlines()]
    # drop header lines like "> build · big-pickle" and empty leading lines
    cleaned=[]
    for l in lines:
        s=l.strip()
        if not s: 
            if cleaned: cleaned.append('')
            continue
        if s.startswith('>') and 'big-pickle' in s.lower():
            continue
        if s.lower().startswith('build ·'):
            continue
        cleaned.append(l)
    # trim
    out='\n'.join(cleaned).strip()
    return out

def call_bigpickle(prompt, mode='small', timeout=120):
    if mode=='small':
        full = f"Answer briefly and exactly.\nQuestion: {prompt}\nAnswer:"
    else:
        full = f"Think step by step, then give the final answer clearly.\nQuestion: {prompt}\nFinal answer:"
    t0=time.time()
    try:
        r=subprocess.run(['opencode','run','--model',MODEL,full], capture_output=True,text=True,timeout=timeout)
        dt=time.time()-t0
        raw=(r.stdout or '')
        out=parse_opencode_output(raw)
        err=(r.stderr or '').strip()
        return {
            'mode':mode,'latency_s':round(dt,4),'output':out[:2000],
            'input_tokens_proxy':max(1,len(full.split())),'output_tokens_proxy':max(1,len(out.split())),
            'returncode':r.returncode,'error':err[-300:] if err else ''
        }
    except subprocess.TimeoutExpired as e:
        dt=time.time()-t0
        raw=((e.stdout or '') if isinstance(e.stdout,str) else '')
        return {
            'mode':mode,'latency_s':round(dt,4),'output':parse_opencode_output(raw)[:2000],
            'input_tokens_proxy':max(1,len(full.split())),'output_tokens_proxy':0,
            'returncode':124,'error':'timeout'
        }
    except Exception as e:
        dt=time.time()-t0
        return {'mode':mode,'latency_s':round(dt,4),'output':'','input_tokens_proxy':max(1,len(full.split())),'output_tokens_proxy':0,'returncode':1,'error':str(e)[:300]}

def numeric_equal(expected, got, tol):
    try:
        e=re.findall(r'-?\d+\.?\d*(?:e[+-]?\d+)?', str(expected).replace(',',''))
        g=re.findall(r'-?\d+\.?\d*(?:e[+-]?\d+)?', str(got).replace(',',''))
        if not e or not g: return False
        return abs(float(e[0])-float(g[0])) <= max(tol, 1e-9*abs(float(e[0])))
    except Exception:
        return False

def validate_answer(q, output):
    v=q['validation_type']; exp=q['expected']
    if v=='exact':
        out=str(output).strip().lower(); ex=str(exp).strip().lower()
        if not out: return False
        if ex in out: return True
        toks=out.split()
        return toks[-1].strip(' .:`')==ex if toks else False
    if v=='numeric_tol':
        return numeric_equal(exp, output, q.get('tolerance') or 1e-6)
    if v=='corpus_lookup':
        return None
    return None

P_IDLE_W=8.0; K_OUT_J_PER_TOK=0.02; K_IN_J_PER_TOK=0.005
def energy_proxy(latency_s,in_tok,out_tok):
    return P_IDLE_W*latency_s + K_OUT_J_PER_TOK*out_tok + K_IN_J_PER_TOK*in_tok

start=time.time()
processed=0
with open(LOG,'a') as logf:
    for n,q in enumerate(sample,1):
        if q['qid'] in done:
            continue
        small=call_bigpickle(q['question'], mode='small')
        large=call_bigpickle(q['question'], mode='large')
        small_ok=validate_answer(q, small['output'])
        large_ok=validate_answer(q, large['output'])
        small_E=energy_proxy(small['latency_s'], small['input_tokens_proxy'], small['output_tokens_proxy'])
        large_E=energy_proxy(large['latency_s'], large['input_tokens_proxy'], large['output_tokens_proxy'])
        dirs={}
        dirs['always_small']={'E_proxy_j':round(small_E,6),'correct':small_ok,'latency_s':small['latency_s']}
        dirs['always_large']={'E_proxy_j':round(large_E,6),'correct':large_ok,'latency_s':large['latency_s']}
        if small_ok is True:
            dirs['heuristic_cascade']={'E_proxy_j':round(small_E,6),'correct':small_ok,'latency_s':small['latency_s'],'path':'small'}
        else:
            dirs['heuristic_cascade']={'E_proxy_j':round(small_E+large_E,6),'correct':large_ok,'latency_s':round(small['latency_s']+large['latency_s'],4),'path':'small->large'}
        tau=0.7; p_small_pred=0.65; p_large_pred=0.85
        candidates=[('small',p_small_pred,small_E,small_ok,small['latency_s']),('large',p_large_pred,large_E,large_ok,large['latency_s'])]
        feas=[c for c in candidates if c[1]>=tau]
        chosen=min(feas,key=lambda x:(x[2],-x[1])) if feas else max(candidates,key=lambda x:(x[1],-x[2]))
        dirs['jroute_proxy']={'E_proxy_j':round(chosen[2],6),'correct':chosen[3],'latency_s':chosen[4],'chosen':chosen[0],'tau':tau}

        prefix_group=q['family']
        prefix_tokens={'math_landauer':128,'math_joule':64,'math_j_per_correct':128,'jroute_constraint':128,'jroute_select':256,'cascade_energy':128,'kv_bytes':128,'deltaB':192,'bytes_energy':128,'slo_feasible':128,'prefix_reuse':64,'paper_match':256,'patent_match':256,'cross_compare':320}.get(prefix_group,128)
        shared=prefix_tokens*0.7
        sched={}
        for sname,reuse_factor,locality_penalty in [('no_locality',0.0,1.0),('kv_only',0.7,0.6),('weight_only',0.2,0.7),('mdb_unified',0.8,0.4)]:
            reuse=shared*reuse_factor
            moved=max(0,(prefix_tokens+q['params'].get('n',256))*4 - reuse*4)*locality_penalty
            sched_lat=small['latency_s']*(0.8+0.4*locality_penalty)
            sched_E=moved*1e-9*5000 + 10*sched_lat
            sched[sname]={'bytes_moved_proxy':round(moved,2),'latency_s_proxy':round(sched_lat,4),'E_proxy_j':round(sched_E,6),'prefix_reuse_ratio':round((reuse/(prefix_tokens+1)),6)}
        rec={
            'qid':q['qid'],'direction':q['direction'],'family':q['family'],
            'model':MODEL,'timestamp':datetime.datetime.now().isoformat(),
            'small':small,'large':large,
            'small_correct':small_ok,'large_correct':large_ok,
            'small_E_proxy_j':round(small_E,6),'large_E_proxy_j':round(large_E,6),
            'routing_directions':dirs,'scheduling_directions':sched,
            'validation':{'has_expected':q['validation_type']!='corpus_lookup','validation_type':q['validation_type']}
        }
        logf.write(json.dumps(rec, ensure_ascii=False)+'\n'); logf.flush()
        processed+=1
        if processed%10==0:
            elapsed=time.time()-start
            print(f'progress {processed} elapsed_s={elapsed:.1f} last_qid={q["qid"]} last_small_ok={small_ok} last_large_ok={large_ok}')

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
        'Only one model used: opencode/big-pickle (per user request). small/large are prompt-mode proxies, not different models.',
        'Energy is proxy (P_idle*latency + token terms), NOT measured hardware joules.',
        'Scheduling is proxy simulation, not real KV/HBM byte counters.',
        'Sampled run, not full 10k x 4 real-model-direction matrix.',
        'External GPU server + NVML/DCGM + multiple real models needed for physical validation.'
    ],
}
SUMMARY.write_text(json.dumps(summary,indent=2))
print('DONE', json.dumps(summary['routing_direction_summary'], indent=2))
