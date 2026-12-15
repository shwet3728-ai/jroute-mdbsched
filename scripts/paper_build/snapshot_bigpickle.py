import json, datetime
from pathlib import Path
root=Path('/Users/shwet/Device-A/research/energy-efficient-ai')
log=root/'results/step2/real_inference_bigpickle/real_inference_log.jsonl'
out=root/'results/step2/real_inference_bigpickle/real_inference_summary_snapshot.json'
rows=[json.loads(l) for l in log.read_text().splitlines() if l.strip()]
def agg_direction(name):
    vals=[r['routing_directions'][name] for r in rows if name in r.get('routing_directions',{})]
    correct=[v['correct'] for v in vals if v['correct'] is not None]
    return {
        'n':len(vals),
        'correct_n':sum(1 for x in correct if x is True),
        'incorrect_n':sum(1 for x in correct if x is False),
        'unknown_n':sum(1 for v in vals if v['correct'] is None),
        'accuracy_on_known': round(sum(1 for x in correct if x is True)/len(correct),4) if correct else None,
        'avg_E_proxy_j': round(sum(v['E_proxy_j'] for v in vals)/len(vals),6) if vals else None,
        'avg_latency_s': round(sum(v['latency_s'] for v in vals)/len(vals),6) if vals else None,
    }
summary={
 'generated_at':datetime.datetime.now().isoformat(),
 'snapshot':True,
 'model':'opencode/big-pickle',
 'questions_completed':len(rows),
 'real_llm_calls':len(rows)*2,
 'routing_direction_summary':{k:agg_direction(k) for k in ['always_small','always_large','heuristic_cascade','jroute_proxy']},
 'note':'Snapshot while run may still be in progress. Energy is proxy only.'
}
out.write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
